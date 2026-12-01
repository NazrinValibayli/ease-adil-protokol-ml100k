# -*- coding: utf-8 -*-
"""K3.5 hata analizi — BPR baseline (test.yaml) ve bpr-varsayilan (RecBole varsayilani).

Tekrar calistirma (Git Bash, WS kokunden):
  PYTHONIOENCODING=utf-8 python -I -X utf8 scripts/hata_analizi.py
  (K5'te kazanan icin: --varyantlar baseline,<kazanan> ile ayni betik -> once/sonra.)
  K4 tur kirilimi (Tur 1 ornegi; ebeveyn ilk sirada, farklar varyant - ebeveyn):
  ... scripts/hata_analizi.py --varyantlar bpr-varsayilan,itemknn-varsayilan,neumf-varsayilan,lightgcn-varsayilan       --cikti tur1 --kesim 20261010-074000 --fark-yonu digeri-eksi-ilk   -> sonuclar/tur1-*.csv/json

YALNIZ VALIDATION. Split JSON'u okunurken 'test' anahtari hemen silinir; test'e hicbir yerde bakilmaz.
Egitim yok; Pop referansi train populerliginden analitik hesaplanir.
Ciktilar: sonuclar/hata-analizi-kirilim.csv (uzun bicim), sonuclar/hata-analizi-ozet.json,
          sonuclar/hata-analizi-dinamik.csv, sonuclar/hata-analizi-eslesmis.csv
NOT (2026-10-10): dinamik bolumdeki MRR secim epochu RecBole'a uyduruldu (esitlikte SON argmax). Bu tarihten
once uretilmis *-dinamik.csv / *-ozet.json 'dinamik_ozet' degerleri bpr-varsayilan s2023'te eski (0.0032 yerine 0.0055);
duzeltilmis cikti: sonuclar/*-z2duzeltme-dinamik.csv. Diger tum ciktilar bu degisiklikten etkilenmez.
"""
import argparse, csv, glob, json, math, os, sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

WS = Path(__file__).resolve().parents[1]
K = 10
N_ITEM = 1682  # gercek katalog (PAD haric), data_manifest

ap = argparse.ArgumentParser()
ap.add_argument("--varyantlar", default="baseline,bpr-varsayilan")
ap.add_argument("--seedler", default="2020,2021,2022,2023,2024")
ap.add_argument("--cikti", default="hata-analizi", help="cikti dosya oneki (sonuclar/<onek>-kirilim.csv ...); K4 turlari icin orn. tur1")
ap.add_argument("--kesim", default="", help="yalniz run id'si (ilk 15 karakter, YYYYMMDD-HHMMSS) <= kesim olan kosumlar; arka planda kosan kuyruklari dislamak icin")
ap.add_argument("--fark-yonu", default="ilk-eksi-digeri", choices=["ilk-eksi-digeri", "digeri-eksi-ilk"],
                help="eslestirilmis farklar: varsayilan VARS[0]-VARS[i] (K3.5 ile uyumlu); K4'te digeri-eksi-ilk = varyant - ebeveyn")
args = ap.parse_args()
VARS = args.varyantlar.split(",")
SEEDS = [int(s) for s in args.seedler.split(",")]
REF = VARS[0]
PARES = ([(REF, v) for v in VARS[1:]] if args.fark_yonu == "ilk-eksi-digeri" else [(v, REF) for v in VARS[1:]]) + [(v, "pop") for v in VARS]


def gecerli_kosum(var, seed):
    """rc=0 ve metrics.json olan EN SON kosum (rc=1 olanlar elenir)."""
    adaylar = sorted(glob.glob(str(WS / "runs" / f"*_{var}_s{seed}")))
    secilen = None
    for a in adaylar:
        d = Path(a)
        if args.kesim and d.name[:15] > args.kesim:
            continue
        try:
            done = json.loads((d / ".done").read_text(encoding="utf-8"))
        except Exception:
            continue
        if int(done.get("rc", 1)) == 0 and (d / "metrics.json").exists():
            secilen = d
    if secilen is None:
        sys.exit(f"gecerli kosum yok: {var} s{seed}")
    return secilen


def split_yukle(seed):
    d = json.loads((WS / "data" / "splits" / f"ml-100k_RS811_RO_user_seed{seed}.json").read_text(encoding="utf-8"))
    d.pop("test", None)  # TEST KILITLI — kullanilmaz
    tr = pd.DataFrame(d["train"], columns=["user_id", "item_id"]).astype(int)
    va = pd.DataFrame(d["valid"], columns=["user_id", "item_id"]).astype(int)
    return tr, va


def ndcg_k(hits_ranks, n_pos, k=K):
    dcg = sum(1.0 / math.log2(r + 1) for r in hits_ranks)
    idcg = sum(1.0 / math.log2(r + 1) for r in range(1, min(n_pos, k) + 1))
    return dcg / idcg if idcg > 0 else 0.0


users = pd.read_csv(WS / "data" / "ml-100k" / "ml-100k.user", sep="\t")
users.columns = [c.split(":")[0] for c in users.columns]
users["user_id"] = users["user_id"].astype(int)
users["yas_grup"] = pd.cut(users["age"], [0, 24, 34, 44, 200], labels=["<25", "25-34", "35-44", "45+"])

satirlar = []      # uzun bicim kirilim
ozet = {"kosumlar": {}, "seed": {}}
dinamik = []
eslesmis = []
pu_all = {}        # (var, seed) -> per-user df (pop dahil)

for seed in SEEDS:
    tr, va = split_yukle(seed)
    pop = tr.groupby("item_id").size()
    pop_full = pd.Series(0, index=range(1, N_ITEM + 1)).add(pop, fill_value=0).astype(int)
    # head = train populerligine gore en ust %20 oge (336); esitlikte item_id artan
    sirali = pop_full.reset_index().rename(columns={"index": "item_id", 0: "pop"})
    sirali.columns = ["item_id", "pop"]
    sirali = sirali.sort_values(["pop", "item_id"], ascending=[False, True]).reset_index(drop=True)
    n_head = int(round(0.2 * N_ITEM))
    head_set = set(sirali["item_id"].iloc[:n_head])
    # populerlik bandi (oge sayisina gore 5 dilim) — ince kirilim
    sirali["pop_bant"] = pd.qcut(np.arange(N_ITEM), 5, labels=["P1_en_populer", "P2", "P3", "P4", "P5_kuyruk"])
    bant = dict(zip(sirali["item_id"], sirali["pop_bant"]))
    tr_set = tr.groupby("user_id")["item_id"].apply(set).to_dict()
    va_set = va.groupby("user_id")["item_id"].apply(set).to_dict()
    n_train_u = tr.groupby("user_id").size()

    # --- Pop referansi (analitik; kullanicinin train ogeleri haric) ---
    pop_list = list(sirali["item_id"])
    pop_rows, pop_preds = [], []
    for u, vs in va_set.items():
        seen = tr_set.get(u, set())
        top = []
        for it in pop_list:
            if it not in seen:
                top.append(it)
                if len(top) == K:
                    break
        hr = [r + 1 for r, it in enumerate(top) if it in vs]
        pop_rows.append({"user_id": u, "recall@10": len(hr) / len(vs), "ndcg@10": ndcg_k(hr, len(vs)),
                         "hit@10": float(len(hr) > 0)})
        pop_preds += [{"user_id": u, "rank": r + 1, "item_id": it, "hit": int(it in vs)} for r, it in enumerate(top)]
    popdf = pd.DataFrame(pop_rows)
    pop_pred_df = pd.DataFrame(pop_preds)

    # valid gercek ogeleri: head/kuyruk
    va["head"] = va["item_id"].isin(head_set)
    va["pop"] = va["item_id"].map(pop_full).fillna(0)
    va["bant"] = va["item_id"].map(bant)
    ozet["seed"][seed] = {
        "n_head": n_head,
        "valid_head_payi": float(va["head"].mean()),
        "valid_ort_pop": float(va["pop"].mean()),
        "valid_kuyruk_oge_soguk(train_pop=0)": int((va["pop"] == 0).sum()),
    }

    modeller = {}
    for var in VARS:
        rd = gecerli_kosum(var, seed)
        m = json.loads((rd / "metrics.json").read_text(encoding="utf-8"))
        pu = pd.read_csv(rd / "per_user_valid.csv")
        pr = pd.read_csv(rd / "preds_valid_top10.csv")
        # tutarlilik: preds'ten yeniden hesaplanan recall per_user ile ayni mi
        hcount = pr.groupby("user_id")["hit"].sum()
        rec2 = (hcount / pu.set_index("user_id")["n_valid"]).reindex(pu["user_id"]).values
        assert np.allclose(rec2, pu["recall@10"].values, atol=1e-5), f"{rd.name}: preds/per_user tutarsiz"
        assert abs(pu["recall@10"].mean() - m["valid_recall@10"]) < 1e-3, f"{rd.name}: per_user ort != metrics"
        # train pop uyumu (kosumun item_train_pop'u == split'ten hesaplanan)
        assert (pr["item_id"].map(pop_full).values == pr["item_train_pop"].values).all(), f"{rd.name}: pop uyumsuz"
        # valid set uyumu
        assert (pu.set_index("user_id")["n_valid"] == pd.Series({u: len(v) for u, v in va_set.items()}).reindex(pu["user_id"]).values).all()
        ozet["kosumlar"][f"{var}_s{seed}"] = {"run": rd.name, **{k: m[k] for k in ["valid_recall@10", "valid_ndcg@10", "valid_mrr@10", "best_epoch", "epoch_sayisi", "egitim_sure_sn", "epoch_tren_ort_sn", "epoch_deger_ort_sn", "n_param", "n_train_batch"]}}
        modeller[var] = (pu[["user_id", "recall@10", "ndcg@10", "hit@10"]], pr[["user_id", "rank", "item_id", "hit"]], m, rd)

        # dinamik
        prog = [json.loads(l) for l in (rd / "progress.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
        P = pd.DataFrame(prog)
        # DUZELTME 2026-10-10 (Faz 2, tahlil-tur2 sari bayrak #8): RecBole 1.2.1 utils.early_stopping `value >= best`
        # ile gunceller -> 4 haneli esitlikte SON en iyi epoch secilir. Eski kod ilk argmax'i aliyordu (bpr-varsayilan s2023: 89 yerine 90).
        _v = P["valid_mrr@10"].values
        i_mrr = int(len(_v) - 1 - _v[::-1].argmax())  # son maksimum (RecBole secimi)
        i_rec = int(P["valid_recall@10"].values.argmax())
        dinamik.append({
            "varyant": var, "seed": seed, "run": rd.name, "best_epoch_metrics": m["best_epoch"],
            "mrr_tepe_epoch": int(P["epoch"].iloc[i_mrr]), "recall_tepe_epoch": int(P["epoch"].iloc[i_rec]),
            "son_epoch": int(P["epoch"].iloc[-1]), "epoch_sayisi": len(P),
            "recall_mrr_seciminde": float(P["valid_recall@10"].iloc[i_mrr]),
            "recall_gozlenen_tepe": float(P["valid_recall@10"].iloc[i_rec]),
            "recall_son_epoch": float(P["valid_recall@10"].iloc[-1]),
            "kayip_recall": float(P["valid_recall@10"].iloc[i_rec] - P["valid_recall@10"].iloc[i_mrr]),
            "ndcg_mrr_seciminde": float(P["valid_ndcg@10"].iloc[i_mrr]),
            "ndcg_gozlenen_tepe": float(P["valid_ndcg@10"].max()),
            "recall_tepe_son_epochta_mi": int(i_rec == len(P) - 1),
            "son5_recall_egimi_per_epoch": float(np.polyfit(P["epoch"].iloc[-5:], P["valid_recall@10"].iloc[-5:], 1)[0]) if len(P) >= 2 else float("nan"),
            "loss_son": float(P["loss"].iloc[-1]),
        })
    modeller["pop"] = (popdf, pop_pred_df, None, None)

    for name, (pu, pr, m, rd) in modeller.items():
        d = pu.merge(users[["user_id", "age", "yas_grup", "gender", "occupation"]], on="user_id", how="left")
        d["n_train"] = d["user_id"].map(n_train_u)
        d["n_valid"] = d["user_id"].map(lambda u: len(va_set[u]))
        d["akt_ceyrek"] = pd.qcut(d["n_train"], 4, labels=["Q1_seyrek", "Q2", "Q3", "Q4_yogun"])
        d["recall_tavan"] = np.minimum(1.0, K / d["n_valid"])
        pu_all[(name, seed)] = d
        # oneriler: populerlik
        pr = pr.copy()
        pr["pop"] = pr["item_id"].map(pop_full)
        pr["head"] = pr["item_id"].isin(head_set)
        pr["bant"] = pr["item_id"].map(bant)
        cov = pr["item_id"].nunique() / N_ITEM
        maruz = pr["item_id"].value_counts().reindex(range(1, N_ITEM + 1), fill_value=0).sort_values().values
        n = len(maruz); gini = float((2 * np.arange(1, n + 1) - n - 1).dot(maruz) / (n * maruz.sum()))
        # valid gercek ogelerin isabet orani (head vs kuyruk vs bant)
        hitset = set(zip(pr.loc[pr["hit"] == 1, "user_id"], pr.loc[pr["hit"] == 1, "item_id"]))
        vv = va.copy()
        vv["isabet"] = [(u, i) in hitset for u, i in zip(vv["user_id"], vv["item_id"])]

        def ekle(bolum, grup, metrik, deger, n_birim):
            satirlar.append({"bolum": bolum, "grup": grup, "model": name, "seed": seed,
                             "metrik": metrik, "deger": float(deger), "n_birim": int(n_birim)})
        ekle("genel", "tum", "recall@10", d["recall@10"].mean(), len(d))
        ekle("genel", "tum", "ndcg@10", d["ndcg@10"].mean(), len(d))
        ekle("genel", "tum", "hit@10", d["hit@10"].mean(), len(d))
        for g, s in d.groupby("akt_ceyrek", observed=True):
            ekle("aktivite_ceyrek", g, "recall@10", s["recall@10"].mean(), len(s))
            ekle("aktivite_ceyrek", g, "ndcg@10", s["ndcg@10"].mean(), len(s))
            ekle("aktivite_ceyrek", g, "hit@10", s["hit@10"].mean(), len(s))
            ekle("aktivite_ceyrek", g, "recall_tavan", s["recall_tavan"].mean(), len(s))
            ekle("aktivite_ceyrek", g, "recall/tavan", (s["recall@10"] / s["recall_tavan"]).mean(), len(s))
            ekle("aktivite_ceyrek", g, "n_train_medyan", s["n_train"].median(), len(s))
            ekle("aktivite_ceyrek", g, "n_valid_ort", s["n_valid"].mean(), len(s))
        for col, bol in [("yas_grup", "demografi_yas"), ("gender", "demografi_cinsiyet"), ("occupation", "demografi_meslek")]:
            for g, s in d.groupby(col, observed=True):
                ekle(bol, str(g), "recall@10", s["recall@10"].mean(), len(s))
                ekle(bol, str(g), "ndcg@10", s["ndcg@10"].mean(), len(s))
                ekle(bol, str(g), "n_train_ort", s["n_train"].mean(), len(s))
        ekle("populerlik", "oneri", "head20_payi", pr["head"].mean(), len(pr))
        ekle("populerlik", "oneri", "coverage@10", cov, pr["item_id"].nunique())
        ekle("populerlik", "oneri", "maruziyet_gini", gini, N_ITEM)
        ekle("populerlik", "oneri", "ort_train_pop", pr["pop"].mean(), len(pr))
        ekle("populerlik", "oneri", "medyan_train_pop", pr["pop"].median(), len(pr))
        ekle("populerlik", "valid_gercek", "ort_train_pop", va["pop"].mean(), len(va))
        ekle("populerlik", "valid_gercek", "head20_payi", va["head"].mean(), len(va))
        ekle("populerlik", "oneri/valid", "pop_yanlilik_orani", pr["pop"].mean() / va["pop"].mean(), len(pr))
        for hb, s in vv.groupby("head"):
            ekle("isabet_oge", "head20" if hb else "kuyruk80", "valid_isabet_orani", s["isabet"].mean(), len(s))
        for b, s in vv.groupby("bant", observed=True):
            ekle("isabet_oge_bant", str(b), "valid_isabet_orani", s["isabet"].mean(), len(s))
            ekle("isabet_oge_bant", str(b), "valid_pay", len(s) / len(vv), len(s))
            ekle("isabet_oge_bant", str(b), "oneri_pay", (pr["bant"] == b).mean(), len(pr))
        miss = vv.loc[~vv["isabet"]]
        ekle("isabet_oge", "kuyruk80", "kacirilanlarin_kuyruk_payi", (~miss["head"]).mean(), len(miss))
        ekle("isabet_oge", "kuyruk80", "isabetlerin_kuyruk_payi", (~vv.loc[vv["isabet"], "head"]).mean() if vv["isabet"].any() else 0, int(vv["isabet"].sum()))

    # --- esleştirilmis: kullanici duzeyi (ayni seed = ayni split) ---
    for a, b in PARES:
        if a not in modeller or b not in modeller:
            continue
        A = pu_all[(a, seed)].set_index("user_id")["recall@10"]
        B = pu_all[(b, seed)].set_index("user_id")["recall@10"].reindex(A.index)
        dlt = A - B
        t = stats.ttest_rel(A, B)
        nz = dlt[dlt != 0]
        w = stats.wilcoxon(A, B) if len(nz) > 0 else None
        eslesmis.append({"karsilastirma": f"{a} - {b}", "seed": seed, "n_kullanici": len(dlt),
                         "ort_fark": float(dlt.mean()), "sd_fark": float(dlt.std(ddof=1)),
                         "p05": float(dlt.quantile(0.05)), "medyan": float(dlt.median()), "p95": float(dlt.quantile(0.95)),
                         "pay_sifir": float((dlt == 0).mean()), "pay_A_iyi": float((dlt > 0).mean()), "pay_B_iyi": float((dlt < 0).mean()),
                         "t": float(t.statistic), "p_t": float(t.pvalue),
                         "p_wilcoxon": float(w.pvalue) if w else float("nan")})

kir = pd.DataFrame(satirlar)
agg = kir.groupby(["bolum", "grup", "model", "metrik"], sort=False).agg(
    ort=("deger", "mean"), std=("deger", lambda x: x.std(ddof=1)), n_seed=("deger", "size"),
    n_birim_ort=("n_birim", "mean")).reset_index()
out = WS / "results"
agg.to_csv(out / f"{args.cikti}-kirilim.csv", index=False, float_format="%.5f", encoding="utf-8")
kir.to_csv(out / f"{args.cikti}-kirilim-seed.csv", index=False, float_format="%.6f", encoding="utf-8")
dn = pd.DataFrame(dinamik); dn.to_csv(out / f"{args.cikti}-dinamik.csv", index=False, float_format="%.5f", encoding="utf-8")
es = pd.DataFrame(eslesmis)

# seed duzeyi eslestirilmis (n=5)
seed_tab = kir[(kir.bolum == "genel") & (kir.grup == "tum")].pivot_table(index="seed", columns=["model", "metrik"], values="deger")
for a, b in PARES:
    for met in ["recall@10", "ndcg@10"]:
        A = seed_tab[(a, met)]; B = seed_tab[(b, met)]
        t = stats.ttest_rel(A, B); w = stats.wilcoxon(A, B)
        es = pd.concat([es, pd.DataFrame([{"karsilastirma": f"{a} - {b}", "seed": "seed-duzeyi", "metrik": met,
                         "n_kullanici": len(A), "ort_fark": float((A - B).mean()), "sd_fark": float((A - B).std(ddof=1)),
                         "pay_A_iyi": float(((A - B) > 0).mean()), "t": float(t.statistic), "p_t": float(t.pvalue),
                         "p_wilcoxon": float(w.pvalue)}])], ignore_index=True)
es.to_csv(out / f"{args.cikti}-eslesmis.csv", index=False, float_format="%.6g", encoding="utf-8")

# Fisher birlestirme gerektirmeyen ek: tum seed'ler havuzlu kullanici-farki
for a, b in PARES[:max(1, len(VARS) - 1)] if len(VARS) > 1 else []:
    D = np.concatenate([(pu_all[(a, s)].set_index("user_id")["recall@10"] - pu_all[(b, s)].set_index("user_id")["recall@10"]).values for s in SEEDS])
    ozet[f"havuz_kullanici_fark_{a}_minus_{b}"] = {
        "n": int(len(D)), "ort": float(D.mean()), "sd": float(D.std(ddof=1)), "pay_sifir": float((D == 0).mean()),
        "pay_mutlak_gt_0.1": float((np.abs(D) > 0.1).mean())}
# aktivite ile recall korelasyonu (Spearman), seed basina
ozet["spearman_ntrain_recall"] = {f"{v}_s{s}": float(stats.spearmanr(pu_all[(v, s)]["n_train"], pu_all[(v, s)]["recall@10"]).statistic) for v in VARS + ["pop"] for s in SEEDS}
ozet["spearman_ntrain_precision_proxy_hit"] = {f"{v}_s{s}": float(stats.spearmanr(pu_all[(v, s)]["n_train"], pu_all[(v, s)]["hit@10"]).statistic) for v in VARS + ["pop"] for s in SEEDS}
# dinamik + hiz ozeti (varyant basina, seed'ler arasi)
ozet["dinamik_ozet"] = {}
for v, g in dn.groupby("varyant"):
    ks = [ozet["kosumlar"][f"{v}_s{s}"] for s in SEEDS]
    ozet["dinamik_ozet"][v] = {
        "best_epoch_liste": g["best_epoch_metrics"].tolist(),
        "best_epoch_ort": float(g["best_epoch_metrics"].mean()), "best_epoch_std": float(g["best_epoch_metrics"].std(ddof=1)),
        "recall_tepe_minus_mrr_tepe_epoch": (g["recall_tepe_epoch"] - g["mrr_tepe_epoch"]).tolist(),
        "kayip_recall_ort": float(g["kayip_recall"].mean()), "kayip_recall_std": float(g["kayip_recall"].std(ddof=1)),
        "kayip_recall_min": float(g["kayip_recall"].min()), "kayip_recall_max": float(g["kayip_recall"].max()),
        "recall_mrr_seciminde_ort": float(g["recall_mrr_seciminde"].mean()),
        "recall_gozlenen_tepe_ort": float(g["recall_gozlenen_tepe"].mean()),
        "kayip_ndcg_ort": float((g["ndcg_gozlenen_tepe"] - g["ndcg_mrr_seciminde"]).mean()),
        "recall_tepe_son_epochta_sayi": int(g["recall_tepe_son_epochta_mi"].sum()),
        "epoch_tren_ort_sn": float(np.mean([k["epoch_tren_ort_sn"] for k in ks])),
        "epoch_tren_std_sn": float(np.std([k["epoch_tren_ort_sn"] for k in ks], ddof=1)),
        "epoch_deger_ort_sn": float(np.mean([k["epoch_deger_ort_sn"] for k in ks])),
        "egitim_sure_ort_sn": float(np.mean([k["egitim_sure_sn"] for k in ks])),
        "epoch_sayisi_ort": float(np.mean([k["epoch_sayisi"] for k in ks])),
        "n_param": sorted({k["n_param"] for k in ks}), "param_MB_float32": sorted({round(k["n_param"] * 4 / 2**20, 3) for k in ks}), "n_train_batch": sorted({k["n_train_batch"] for k in ks}),
    }
# ceyrek basina BPR - Pop farki (seed ort.)
q = agg[(agg.bolum == "aktivite_ceyrek") & (agg.metrik.isin(["recall@10", "hit@10"]))].pivot_table(index=["grup", "metrik"], columns="model", values="ort")
q[f"{REF}_minus_pop"] = q[REF] - q["pop"]; q[f"{REF}_div_pop"] = q[REF] / q["pop"]
ozet["ceyrek_bpr_vs_pop"] = {f"{a}|{b}": r.to_dict() for (a, b), r in q.iterrows()}
G = agg[(agg.bolum == "genel") & (agg.grup == "tum") & (agg.metrik == "recall@10")].set_index("model")
ozet["turetilmis"] = {
    f"{REF}_div_pop_recall": float(G.loc[REF, "ort"] / G.loc["pop", "ort"]),
    f"pop_payi_{REF}_recall": float(G.loc["pop", "ort"] / G.loc[REF, "ort"]),
    **{f"var_orani_pop_div_{v}".replace("bpr-varsayilan", "bprvarsayilan"): float((G.loc["pop", "std"] / G.loc[v, "std"]) ** 2) for v in VARS},
    f"mrr_secim_kaybi_div_seed_std_{REF}": float(ozet["dinamik_ozet"][REF]["kayip_recall_ort"] / G.loc[REF, "std"]),
}
print("turetilmis:", ozet["turetilmis"])
(out / f"{args.cikti}-ozet.json").write_text(json.dumps(ozet, ensure_ascii=False, indent=1, default=str), encoding="utf-8")

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
print(agg.to_string(index=False))
print(dn.to_string(index=False))
print(es.to_string(index=False))
print(json.dumps({k: v for k, v in ozet.items() if k == "seed" or k.startswith("havuz_")}, indent=1, default=str))
print(json.dumps(ozet["dinamik_ozet"], indent=1, default=str))
print(q.to_string())
sp = ozet["spearman_ntrain_recall"]; print("spearman n_train~recall:", {k: round(v, 3) for k, v in sp.items()})
