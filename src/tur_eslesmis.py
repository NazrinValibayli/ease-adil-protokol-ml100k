"""Tur tahlili: kart (cocuk varyant) vs KENDI ebeveyni eslestirilmis kiyas (yalniz VALIDATION).
Kullanim (WS kokunden):
  PY -I -X utf8 scripts/tur_eslesmis.py --ciftler bpr-varsayilan-r10:bpr-varsayilan,neumf-varsayilan-r10:neumf-varsayilan,lightgcn-varsayilan-r10:lightgcn-varsayilan \
     --kirilim sonuclar/tur2-kirilim-seed.csv --kesim 20261010-082800 --cikti sonuclar/tur2-eslesmis-kart.csv
Girdi: runs/*/metrics.json + progress.jsonl (.done damgali), <kirilim>-seed.csv (hata_analizi.py ciktisi).
Cikti: kart basina seed duzeyi satirlar + ozet (stdout JSON). Test metriklerine bakmaz.
"""
import argparse, json, hashlib
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats

ap = argparse.ArgumentParser()
ap.add_argument("--ciftler", required=True)
ap.add_argument("--kirilim", required=True)
ap.add_argument("--kesim", default="")
ap.add_argument("--seedler", default="2020,2021,2022,2023,2024")
ap.add_argument("--cikti", required=True)
a = ap.parse_args()
WS = Path(__file__).resolve().parent.parent
RUNS = WS / "runs"
SEEDS = [int(s) for s in a.seedler.split(",")]


def kosum(var, seed):
    c = [d for d in RUNS.iterdir() if d.is_dir() and d.name.endswith(f"_{var}_s{seed}") and (d / ".done").exists()
         and (d / "metrics.json").exists() and (not a.kesim or d.name[:15] <= a.kesim)]
    return sorted(c)[-1] if c else None


def prog(d):
    return [json.loads(l) for l in (d / "progress.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]


def md5(p):
    return hashlib.md5(p.read_bytes()).hexdigest() if p.exists() else None


K = pd.read_csv(a.kirilim)
IK = [("populerlik", "oneri", "coverage@10"), ("populerlik", "oneri", "head20_payi"),
      ("isabet_oge", "kuyruk80", "valid_isabet_orani"), ("isabet_oge", "head20", "valid_isabet_orani"),
      ("populerlik", "oneri/valid", "pop_yanlilik_orani"), ("populerlik", "oneri", "maruziyet_gini"),
      ("aktivite_ceyrek", "Q1_seyrek", "hit@10"), ("aktivite_ceyrek", "Q1_seyrek", "recall@10"),
      ("aktivite_ceyrek", "Q4_yogun", "recall@10")]


def kir(var, seed, b, g, m):
    r = K[(K.bolum == b) & (K.grup == g) & (K.model == var) & (K.seed == seed) & (K.metrik == m)]
    return float(r.deger.iloc[0]) if len(r) else np.nan


satir, ozet = [], {}
for cift in a.ciftler.split(","):
    c, e = cift.split(":")
    for s in SEEDS:
        dc, de = kosum(c, s), kosum(e, s)
        mc, me = json.loads((dc / "metrics.json").read_text("utf-8")), json.loads((de / "metrics.json").read_text("utf-8"))
        pc, pe = prog(dc), prog(de)
        n = min(len(pc), len(pe))
        det = max(max(abs(pc[i]["loss"] - pe[i]["loss"]), abs(pc[i]["valid_recall@10"] - pe[i]["valid_recall@10"]),
                      abs(pc[i]["valid_mrr@10"] - pe[i]["valid_mrr@10"])) for i in range(n))
        rec_e = [p["valid_recall@10"] for p in pe]
        r = {"kart_cocuk": c, "ebeveyn": e, "seed": s, "run_cocuk": dc.name, "run_ebeveyn": de.name,
             "det_max_fark_ortak_epoch": det, "ortak_epoch": n,
             "epoch_cocuk": len(pc), "epoch_ebeveyn": len(pe),
             "best_cocuk": mc.get("best_epoch"), "best_ebeveyn": me.get("best_epoch"),
             "sure_cocuk": mc.get("egitim_sure_sn"), "sure_ebeveyn": me.get("egitim_sure_sn"),
             # oracle: ebeveyn penceresindeki R@10 tepesi - RecBole'un sectigi (metrics.json) deger
             "oracle_bedel_ebeveyn": max(rec_e) - me["valid_recall@10"],
             # durma kaymasi: cocugun sectigi - ebeveyn penceresinin R@10 tepesi
             "durma_kaymasi": mc["valid_recall@10"] - max(rec_e)}
        for m in ["valid_recall@10", "valid_ndcg@10", "valid_mrr@10", "valid_hit@10"]:
            r[f"{m}_c"], r[f"{m}_e"], r[f"d_{m}"] = mc[m], me[m], mc[m] - me[m]
        for b, g, m in IK:
            k = f"{g}:{m}"
            r[f"{k}_c"], r[f"{k}_e"] = kir(c, s, b, g, m), kir(e, s, b, g, m)
            r[f"d_{k}"] = r[f"{k}_c"] - r[f"{k}_e"]
        r["md5_peruser_c"] = md5(dc / "per_user_valid.csv")
        satir.append(r)
df = pd.DataFrame(satir)
df.to_csv(a.cikti, index=False, float_format="%.6g", encoding="utf-8")
for c, g in df.groupby("kart_cocuk"):
    o = {}
    for col in [x for x in df.columns if x.startswith("d_")] + ["oracle_bedel_ebeveyn", "durma_kaymasi"]:
        v = g[col].astype(float).values
        t = stats.ttest_1samp(v, 0.0)
        try:
            w = stats.wilcoxon(v).pvalue
        except ValueError:
            w = np.nan
        o[col] = {"ort": round(float(v.mean()), 5), "sd": round(float(v.std(ddof=1)), 5),
                  "pozitif": int((v > 0).sum()), "negatif": int((v < 0).sum()),
                  "p_t": round(float(t.pvalue), 4), "p_w": round(float(w), 4), "seed": [round(float(x), 4) for x in v]}
    for col in ["valid_recall@10_c", "valid_recall@10_e", "valid_ndcg@10_c", "valid_ndcg@10_e"]:
        o[col] = [round(float(g[col].mean()), 4), round(float(g[col].std(ddof=1)), 4)]
    o["det_max"] = float(g.det_max_fark_ortak_epoch.max())
    o["epoch_cocuk"] = g.epoch_cocuk.tolist(); o["epoch_ebeveyn"] = g.epoch_ebeveyn.tolist()
    o["best_cocuk"] = g.best_cocuk.tolist(); o["best_ebeveyn"] = g.best_ebeveyn.tolist()
    o["sure_cocuk_ort"] = float(g.sure_cocuk.mean()); o["sure_ebeveyn_ort"] = float(g.sure_ebeveyn.mean())
    o["rho_best_recall_cocuk"] = float(stats.spearmanr(g.best_cocuk, g["valid_recall@10_c"]).correlation)
    ozet[c] = o
print(json.dumps(ozet, indent=1, ensure_ascii=False))
