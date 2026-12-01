# -*- coding: utf-8 -*-
"""Hakem turu 1 kanıt ekleri (Faz 2, 2026-10-11) — build_evidence.py §(j) tarafından `uret(globals())` ile çağrılır.

Yeni koşum/eğitim YOK: yalnız DWS runs/*/progress.jsonl (epoch başına valid metrikleri), .done, en_iyi.json,
denemeler/*/progress.jsonl, per_user_valid.csv, preds_valid_top10.csv ve not dosyaları okunur.
Eski kayıtlara dokunulmaz; yeni önekler:
  RP.*  RecBole erken durdurma yeniden oynatması (sabır duyarlılığı, ayarlı eğrilerde sabır 10, arama denemeleri)
  SH.*  sıra ayrıştırması (iki sıra + Shapley, r10 ve gerçek varsayılan tabanı)
  BT.*  bağımsız tohum alt kümesi (s2022–2024, n=3)
  ST.*  istatistik (%95 GA, TOST ±0.008, Holm; aile tanımı ST.aile.*)
  ND.*  NDCG/Recall ayrışması (aktivite alt grupları, per_user_valid.csv), ek ölçüt testleri
  KS.*  arama kesik kuralı (v1 / v2-tutarlı), sansür
  LIT.* literatür sayıları (kaynak: literatur), D.* veri/yazılım doğrulama sayıları, H.* hipotez kartı ön-kayıtları
RecBole 1.2.1 kuralı (recbole/utils/utils.py::early_stopping, kaynak doğrulandı): value >= best -> best=value, sayaç=0;
aksi hâlde sayaç += 1 ve sayaç > stopping_step -> dur (yani p+1 ardışık iyileşmeyen değerlendirmede durur; '>=' DEĞİL).
"""
import csv
import json
import math
import re

import numpy as np
from scipy import stats

ESIK_ESDEGER = 0.008  # ön-kayıtlı kart eşiği (|Δ|<0.008 "eşdeğer"); hipotezler/H0x.md Öldürme kuralı
BAGIMSIZ = [2022, 2023, 2024]  # sabır 25 kararından önce eğrisi görülmemiş tohumlar (hakem B1)


def uret(g):
    rec, rel, DWS, MWS = g["rec"], g["rel"], g["DWS"], g["MWS"]
    SEEDS, KISA, MODEL_AD = g["SEEDS"], g["KISA"], g["MODEL_AD"]
    prog, done, mget, oynat = g["prog"], g["done"], g["mget"], g["recbole_oynat"]
    r6, sig = g["r6"], g["sig"]
    T1, T2, T3, P4, R10, ARAMA = g["T1_BEKLENEN"], g["T2"], g["T3"], g["P4"], g["R10"], g["ARAMA"]
    EV = {k["id"]: k for k in g["KAYIT"]}
    srcs = lambda runs, f=".done": ";".join(rel(DWS / "runs" / r / f) for r in runs)
    tkr = lambda df: float(stats.t.ppf(0.975, df))

    # ------------------------------------------------------------ ortak: karşılaştırma sözlüğü (base -> (cocuk, referans, ad))
    CMP = {}
    for k in ["itemknn", "neumf", "lightgcn"]:
        CMP[f"EK.varsayilan.{k}_eksi_bpr"] = (T1[f"{k}-varsayilan"], T1["bpr-varsayilan"], f"{MODEL_AD[k + '-varsayilan']} - BPR", "varsayilan eksen ici")
    for k in ["bpr", "itemknn", "neumf"]:
        CMP[f"EK.ayarli.{k}_ayarli_eksi_lightgcn_ayarli"] = (T3[f"{k}-ayarli"][1], T3["lightgcn-ayarli"][1], f"{MODEL_AD[k + '-ayarli']} - LightGCN (ayarli)", "ayarli eksen ici")
    for m in ["bpr", "neumf", "lightgcn"]:
        CMP[f"P.esl.{m}_s25_eksi_r10"] = (P4[m][1], P4[m][0], f"{MODEL_AD[m + '-varsayilan-r10-s25']} - {MODEL_AD[m + '-varsayilan-r10']}", "sabir kolu (kartsiz)")
        CMP[f"A.esl.{m}_ayarli_eksi_s25"] = (T3[f"{m}-ayarli"][1], P4[m][1], f"{MODEL_AD[m + '-ayarli']} - {MODEL_AD[m + '-varsayilan-r10-s25']}", "Delta_hp")
        CMP[f"EK.eksen_farki.{m}"] = (T3[f"{m}-ayarli"][1], T1[f"{m}-varsayilan"], f"{MODEL_AD[m + '-ayarli']} - {MODEL_AD[m + '-varsayilan']}", "eksen farki")
    CMP["EK.eksen_farki.itemknn"] = (T3["itemknn-ayarli"][1], T1["itemknn-varsayilan"], "ItemKNN (ayarli) - ItemKNN", "eksen farki")
    for cvar, (hip, evar, rows) in T2.items():
        CMP[f"S.esl.{KISA[cvar]}_eksi_ebeveyn"] = ([r["run_cocuk"] for _, r in rows], [r["run_ebeveyn"] for _, r in rows], f"{MODEL_AD[cvar]} - {MODEL_AD[evar]}", f"kart {hip}")
    for cvar in ["bpr-ayarli", "itemknn-ayarli", "neumf-ayarli"]:
        hip, runs, eb, evar = T3[cvar]
        CMP[f"A.esl.{KISA[cvar]}_eksi_kart_ebeveyn"] = (runs, eb, f"{MODEL_AD[cvar]} - {evar} (kart ebeveyni)", f"kart {hip}")
    CMP["A.esl.lightgcn_ayarli_eksi_r10"] = (T3["lightgcn-ayarli"][1], P4["lightgcn"][0], "LightGCN (ayarli) - LightGCN (secim R@10)", "kart H10")
    CMP["A.esl.lightgcn_ayarli_eksi_bpr_ayarli"] = (T3["lightgcn-ayarli"][1], T3["bpr-ayarli"][1], "LightGCN (ayarli) - BPR (ayarli)", "ayarli eksen, modeller arasi")
    CMP["P.esl.lightgcn_s25_eksi_bpr_s25"] = (P4["lightgcn"][1], P4["bpr"][1], "LightGCN (R@10, sabir 25) - BPR (R@10, sabir 25)", "sabir kolu, modeller arasi")

    def dizi(base, m, idx=None):
        c_runs, e_runs = CMP[base][0], CMP[base][1]
        c = np.array([mget(r, "valid_" + m) for r in c_runs]); e = np.array([mget(r, "valid_" + m) for r in e_runs])
        d = np.round(c - e, 6)
        if idx is not None:
            d = d[idx]
        return d

    def pt(d):
        return None if np.all(d == d[0]) else float(stats.ttest_1samp(d, 0.0).pvalue)

    def ga(d, conf=0.95):
        n = len(d); se = d.std(ddof=1) / math.sqrt(n); t = float(stats.t.ppf(0.5 + conf / 2, n - 1))
        return float(d.mean() - t * se), float(d.mean() + t * se), float(se)

    def tost(d, delta=ESIK_ESDEGER):
        n = len(d); se = d.std(ddof=1) / math.sqrt(n); df = n - 1
        p_alt = float(1 - stats.t.cdf((d.mean() + delta) / se, df))   # H0: mu <= -delta
        p_ust = float(stats.t.cdf((d.mean() - delta) / se, df))       # H0: mu >= +delta
        lo, hi, _ = ga(d, 0.90)
        return max(p_alt, p_ust), p_alt, p_ust, lo, hi

    def capraz(base, m, d):
        """yeni hesap = defterdeki kayıt (fark ve p) — eski kayıtlar DEĞİŞMEZ, yalnız okunur."""
        f, p = EV[f"{base}.{m}.fark"], EV[f"{base}.{m}.p_t"]
        assert abs(d.mean() - f["deger"]) < 2e-6, (base, m, d.mean(), f["deger"])
        pp = pt(d)
        assert (pp is None and p["deger"] is None) or abs(pp - p["deger"]) <= 2e-3 * max(p["deger"], 1e-4) + 1e-9, (base, m, pp, p["deger"])
        return [f"{base}.{m}.fark", f"{base}.{m}.p_t"]

    # ============================================================ (1) sabır duyarlılık eğrisi: s25 koşumlarında p = 1..25
    RP_EGRI = {}
    for mod in ["bpr", "neumf", "lightgcn"]:
        r10, r25 = P4[mod][0], P4[mod][1]
        rV = T1[f"{mod}-varsayilan"]
        P_all = [prog(r) for r in r25]
        src = srcs(r25, "progress.jsonl")
        kw = dict(n=5, run_ids=list(r25), eksen="sabir duyarliligi (yeniden oynatma, Tur 4a s25 egrileri)", kanit_turu="yeniden oynatma",
                  hesap="build_evidence.py::recbole_oynat (RecBole 1.2.1 early_stopping birebir: >= ile guncelle, sayac > sabir -> dur)")
        # doğrulama: p=10/p=25 (R@10) gerçek r10/s25 koşumları, p=10 (MRR@10) gerçek varsayılan koşumu
        for i, (P, a10, a25, aV) in enumerate(zip(P_all, r10, r25, rV)):
            m25, m10, mV = done(a25)["metrics"], done(a10)["metrics"], done(aV)["metrics"]
            s, st = oynat(P, "valid_recall@10", 25)
            assert P[s]["epoch"] == m25["best_epoch"] and P[s]["valid_recall@10"] == m25["valid_recall@10"] and st == len(P) - 1 == m25["epoch_sayisi"] - 1, (mod, i)
            s, st = oynat(P, "valid_recall@10", 10)
            assert P[s]["epoch"] == m10["best_epoch"] and abs(P[s]["valid_recall@10"] - m10["valid_recall@10"]) < 1e-9 and P[st]["epoch"] == m10["epoch_sayisi"] - 1, \
                f"{mod} s{SEEDS[i]}: R@10 sabir 10 oynatmasi r10 kosumuyla eslesmedi (epoch {P[s]['epoch']} vs {m10['best_epoch']})"
            s, st = oynat(P, "valid_mrr@10", 10)
            assert st is not None and P[s]["epoch"] == mV["best_epoch"] and abs(P[s]["valid_recall@10"] - mV["valid_recall@10"]) < 1e-9 and P[st]["epoch"] == mV["epoch_sayisi"] - 1, \
                f"{mod} s{SEEDS[i]}: MRR@10 sabir 10 oynatmasi varsayilan kosumla eslesmedi"
        rec(f"RP.{mod}_s25egri.dogrulama", "oynatma_gercek_kosumla_eslesme", MODEL_AD[f"{mod}-varsayilan-r10-s25"], True, "",
            src + ";" + srcs(r10) + ";" + srcs(r25) + ";" + srcs(rV), "assert: R@10 sabir 10 = r10 kosumu, sabir 25 = s25 kosumu; MRR@10 sabir 10 = varsayilan kosum "
            "(secilen epoch, valid_recall@10, durma epochu = epoch_sayisi-1; 5/5 tohum)", run_ids=list(r25) + list(r10) + list(rV),
            eksen=kw["eksen"], aciklama="yorunge-onek ozdesligi (P.*.yorunge_onek_maxfark, T.*.yorunge_ozdeslik_maxfark) sayesinde s25 egrisi sabir <= 25 icin kesin onektir")
        # adım/epoch (gradyan adımı cinsinden sabır)
        nb = sorted({int(done(r)["metrics"]["n_train_batch"]) for r in list(r25) + list(r10)})
        assert len(nb) == 1, (mod, nb)
        rec(f"RP.{mod}.adim_per_epoch", "egitim_yigini_sayisi_epoch_basina", MODEL_AD[f"{mod}-varsayilan-r10-s25"], nb[0], "adim/epoch", srcs(r25),
            "metrics.n_train_batch (10 kosum: r10 + s25, hepsi esit)", sabir10_adim=nb[0] * 10, sabir25_adim=nb[0] * 25, run_ids=list(r25) + list(r10),
            tanim="sabir epoch cinsindendir; gradyan adimi karsiligi = sabir x n_train_batch (eval_step=1)", eksen=kw["eksen"])
        RP_EGRI[mod] = {"recall": {}, "mrr": {}}
        sec25 = [oynat(P, "valid_recall@10", 25)[0] for P in P_all]
        ayni_ilk = []
        for anahtar, ad in [("valid_recall@10", "recall"), ("valid_mrr@10", "mrr")]:
            for p in range(1, 26):
                vals, nd, se_, du_, sans = [], [], [], [], []
                for s, P in zip(SEEDS, P_all):
                    sel, st = oynat(P, anahtar, p)
                    if st is None:
                        sans.append(s)
                    vals.append(P[sel]["valid_recall@10"]); nd.append(P[sel]["valid_ndcg@10"]); se_.append(P[sel]["epoch"])
                    du_.append(None if st is None else P[st]["epoch"])
                a = np.array(vals)
                tam = not sans
                RP_EGRI[mod][ad][p] = (float(a.mean()), float(a.std(ddof=1)), tam)
                rec(f"RP.{mod}_s25egri.secim_{ad}.sabir{p:02d}", "valid_recall@10_oynatma_secimi", MODEL_AD[f"{mod}-varsayilan-r10-s25"],
                    r6(a.mean()) if tam else None, "", src, f"recbole_oynat(anahtar={anahtar}, sabir={p}) her tohumun s25 progress.jsonl egrisinde",
                    std=r6(a.std(ddof=1)) if tam else None, degerler=[float(x) for x in vals], ndcg_ort=r6(np.mean(nd)) if tam else None,
                    secilen_epoch=se_, durma_epoch=du_, sabir=p, secim_olcutu=anahtar.replace("valid_", ""), sansurlu_seed=sans,
                    ort_sansursuz=(r6(np.mean([v for v, s in zip(vals, SEEDS) if s not in sans])) if sans and len(sans) < 5 else None),
                    uyari=(None if tam else f"{len(sans)} tohumda oynatma egri sonuna kadar durmadi (s25 egrisi R@10 kuralinin durdugu yerde biter); "
                           "bu tohumlarin secimi bilinmiyor -> ortalama yazilmadi"), **kw)
            if anahtar == "valid_recall@10":
                for s, P, s25i in zip(SEEDS, P_all, sec25):
                    ilk = 25
                    for p in range(25, 0, -1):
                        if oynat(P, anahtar, p)[0] == s25i:
                            ilk = p
                        else:
                            break
                    ayni_ilk.append(ilk)
        rec(f"RP.{mod}_s25egri.secim_recall.p25_ile_ayni_ilk_sabir", "sabir25_secimini_veren_en_kucuk_sabir", MODEL_AD[f"{mod}-varsayilan-r10-s25"], max(ayni_ilk), "epoch",
            src, "her tohumda p..25 araliginin tumunde secilen epoch = sabir 25 secimi olan en kucuk p; deger = 5 tohumun en buyugu",
            seed_basina=ayni_ilk, tanim="bu degerden itibaren (5/5 tohum) sabir artisi secimi degistirmez", **kw)
        mrr_tam = [p for p in range(1, 26) if RP_EGRI[mod]["mrr"][p][2]]
        rec(f"RP.{mod}_s25egri.secim_mrr.sansursuz_son_sabir", "mrr_oynatmasi_5_tohumda_tanimli_en_buyuk_sabir", MODEL_AD[f"{mod}-varsayilan-r10-s25"],
            max(p for p in range(1, 26) if all(RP_EGRI[mod]["mrr"][q][2] for q in range(1, p + 1))), "epoch", src,
            "MRR@10 secimiyle oynatma s25 egrisi icinde duruyor (5/5 tohum) en buyuk ardisik p", tanimli_sabirlar=mrr_tam, **kw)

    # ============================================================ (2) ters sıra: ayarlı eğrilerde sabır 10 -> "hp önce, sonra sabır"
    SHAP = {}
    for mod in ["bpr", "neumf", "lightgcn"]:
        ra = T3[f"{mod}-ayarli"][1]; r10, r25 = P4[mod][0], P4[mod][1]; rV = T1[f"{mod}-varsayilan"]
        Pa = [prog(r) for r in ra]
        src = srcs(ra, "progress.jsonl")
        kw = dict(run_ids=list(ra), eksen="ters sira ayristirmasi (yeniden oynatma, ayarli egriler)", kanit_turu="yeniden oynatma")
        rp = {"recall@10": [], "ndcg@10": []}; se_, du_, son_ = [], [], []
        for s, P, a in zip(SEEDS, Pa, ra):
            m = done(a)["metrics"]
            sel, st = oynat(P, "valid_recall@10", 25)
            assert P[sel]["epoch"] == m["best_epoch"] and P[sel]["valid_recall@10"] == m["valid_recall@10"] and st == len(P) - 1 == m["epoch_sayisi"] - 1, (mod, s)
            sel, st = oynat(P, "valid_recall@10", 10)
            assert st is not None and st <= len(P) - 1, f"{mod} s{s}: sabir 10 oynatmasi egri icinde durmadi (kapsam yok)"
            rp["recall@10"].append(P[sel]["valid_recall@10"]); rp["ndcg@10"].append(P[sel]["valid_ndcg@10"])
            se_.append(P[sel]["epoch"]); du_.append(P[st]["epoch"]); son_.append(P[-1]["epoch"])
        for km in ["recall@10", "ndcg@10"]:
            a = np.array(rp[km])
            for s, v in zip(SEEDS, a):
                rec(f"RP.{mod}_ayarli.sabir10.{km}.s{s}", f"valid_{km}_oynatma_secimi", f"{MODEL_AD[mod + '-ayarli']} @ sabir 10 (oynatma)", float(v), "",
                    rel(DWS / "runs" / ra[SEEDS.index(s)] / "progress.jsonl"), f"recbole_oynat(valid_recall@10, sabir=10): epoch {se_[SEEDS.index(s)]}",
                    seed=s, **{**kw, "run_ids": [ra[SEEDS.index(s)]]})
            rec(f"RP.{mod}_ayarli.sabir10.{km}.ort", f"valid_{km}_oynatma_secimi", f"{MODEL_AD[mod + '-ayarli']} @ sabir 10 (oynatma)", r6(a.mean()), "", src,
                "recbole_oynat(valid_recall@10, sabir=10), 5 tohum", std=r6(a.std(ddof=1)), n=5, secilen_epoch=se_, durma_epoch=du_, egri_son_epoch=son_,
                kapsam="sabir 10 durma noktasi her tohumda ayarli (sabir 25) egrisinin icinde: durma_epoch < egri_son_epoch", **kw)
        rec(f"RP.{mod}_ayarli.dogrulama", "oynatma_gercek_kosumla_eslesme", MODEL_AD[mod + "-ayarli"], True, "", src + ";" + srcs(ra),
            "assert: sabir 25 oynatmasi = kosumun metrics (best_epoch, valid_recall@10, epoch_sayisi-1); sabir 10 durma noktasi egri icinde (5/5)", **kw,
            aciklama="egitim yorungesi sabirdan bagimsizdir (deterministik CPU; r10->s25 onek ozdesligi P.*.yorunge_onek_maxfark); LightGCN'de 4. hanede tek-birim kayan nokta farki olabilir")
        SHAP[mod] = {}
        for km in ["recall@10", "ndcg@10"]:
            vr10 = np.array([mget(r, "valid_" + km) for r in r10]); vs25 = np.array([mget(r, "valid_" + km) for r in r25])
            va = np.array([mget(r, "valid_" + km) for r in ra]); vV = np.array([mget(r, "valid_" + km) for r in rV]); vp = np.array(rp[km])
            R = lambda x: np.round(x, 6)
            dA_s, dA_h = R(vs25 - vr10), R(va - vs25)      # sıra A: sabır önce (defterdeki zincir)
            dB_h, dB_s = R(vp - vr10), R(va - vp)          # sıra B: hp önce (yeni, oynatma)
            top = R(va - vr10); sec = R(vr10 - vV); topV = R(va - vV)
            assert np.allclose(dA_s + dA_h, top, atol=2e-6) and np.allclose(dB_h + dB_s, top, atol=2e-6)
            ids_A = capraz(f"P.esl.{mod}_s25_eksi_r10", km, dA_s) + capraz(f"A.esl.{mod}_ayarli_eksi_s25", km, dA_h) if km in ("recall@10", "ndcg@10") else []
            phi_s, phi_h = (dA_s + dB_s) / 2, (dA_h + dB_h) / 2
            SHAP[mod][km] = dict(dA_s=dA_s, dA_h=dA_h, dB_h=dB_h, dB_s=dB_s, phi_s=phi_s, phi_h=phi_h, top=top, sec=sec, topV=topV)
            base = f"SH.{mod}.r10taban"
            ssrc = src + ";" + srcs(list(ra) + list(r10) + list(r25))
            kk = dict(n=5, eksen="ters sira ayristirmasi", run_ids=list(ra) + list(r10) + list(r25))

            def yaz_fark(id_, ad, d, konum, **ek):
                lo, hi, se = ga(d); p = pt(d)
                rec(id_, f"esl_fark_{km}", ad, r6(d.mean()), "", ssrc, konum, std=r6(d.std(ddof=1)), std_anlami="sd_fark", p_t=None if p is None else sig(p),
                    ga95=[r6(lo), r6(hi)], pozitif_seed=int((d > 0).sum()), sifir_seed=int((d == 0).sum()), seed_degerleri=[float(x) for x in d],
                    hesap="eslestirilmis (ayni tohum); p = scipy ttest_1samp(d) = ttest_rel; GA = ort +- t(0.975, 4) sd/sqrt(5)", **kk, **ek)
            yaz_fark(f"{base}.hp_once.delta_hp.{km}", f"{MODEL_AD[mod + '-ayarli']} @ sabir 10 - {MODEL_AD[mod + '-varsayilan-r10']}", dB_h,
                     "RP.<mod>_ayarli.sabir10 (oynatma) - r10 kosumu .done", sira="B: r10 -> +hp (sabir 10) -> +sabir 25")
            yaz_fark(f"{base}.hp_once.delta_sabir.{km}", f"{MODEL_AD[mod + '-ayarli']} - {MODEL_AD[mod + '-ayarli']} @ sabir 10", dB_s,
                     "ayarli kosum .done - RP.<mod>_ayarli.sabir10 (oynatma)", sira="B: r10 -> +hp (sabir 10) -> +sabir 25")
            for nm, d in [("sabir", phi_s), ("hp", phi_h)]:
                lo, hi, se = ga(d); p = pt(d)
                rec(f"{base}.shapley.{nm}.{km}", f"shapley_payi_{km}", MODEL_AD[mod + "-ayarli"], r6(d.mean()), "", "evidence.json (turetilmis)",
                    f"phi_{nm} = (Delta_{nm}^A + Delta_{nm}^B)/2 tohum basina; A: sabir once ({'P.esl.' + mod + '_s25_eksi_r10' if nm == 'sabir' else 'A.esl.' + mod + '_ayarli_eksi_s25'}), "
                    f"B: hp once ({base}.hp_once.delta_{nm}.{km})", std=r6(d.std(ddof=1)), ga95=[r6(lo), r6(hi)], p_t=None if p is None else sig(p),
                    pay=r6(d.mean() / top.mean()) if top.mean() else None, toplam=r6(top.mean()), seed_degerleri=[float(x) for x in d],
                    kaynak_idler=ids_A + [f"{base}.hp_once.delta_{nm}.{km}"], turetilmis="2 faktorlu Shapley (iki siranin ortalamasi); phi_sabir + phi_hp = toplam (assert)",
                    **kk)
            assert np.allclose(phi_s + phi_h, top, atol=2e-6)
            rec(f"{base}.siralar.{km}", f"sira_ayristirmasi_{km}", MODEL_AD[mod + "-ayarli"], r6(top.mean()), "", "evidence.json (turetilmis)",
                "toplam = ayarli - r10 (ayni tohum); iki sira", sira_A_sabir_once={"sabir": r6(dA_s.mean()), "hp": r6(dA_h.mean()),
                                                                                  "sabir_payi": r6(dA_s.mean() / top.mean()) if top.mean() else None},
                sira_B_hp_once={"hp": r6(dB_h.mean()), "sabir": r6(dB_s.mean()), "sabir_payi": r6(dB_s.mean() / top.mean()) if top.mean() else None},
                shapley={"sabir": r6(phi_s.mean()), "hp": r6(phi_h.mean()), "sabir_payi": r6(phi_s.mean() / top.mean()) if top.mean() else None},
                kaynak_idler=ids_A + [f"{base}.hp_once.delta_hp.{km}", f"{base}.hp_once.delta_sabir.{km}"], **kk)
            # gerçek varsayılan tabanı: önce seçim ölçütü adımı (V -> r10, sabit ilk adım), kalan 2 faktör Shapley
            bV = f"SH.{mod}.vtaban"
            capraz(f"EK.eksen_farki.{mod}", km, topV)
            if km == "recall@10" or f"S.esl.{KISA[mod + '-varsayilan-r10']}_eksi_ebeveyn.{km}.fark" in EV:
                fk = EV[f"S.esl.{KISA[mod + '-varsayilan-r10']}_eksi_ebeveyn.{km}.fark"]["deger"]
                assert abs(sec.mean() - fk) < 2e-6, (mod, km, sec.mean(), fk)
            tV = topV.mean()
            rec(f"{bV}.{km}", f"sira_ayristirmasi_gercek_varsayilan_tabani_{km}", MODEL_AD[mod + "-ayarli"], r6(tV), "", "evidence.json (turetilmis)",
                "toplam = ayarli - varsayilan (MRR@10, sabir 10) = EK.eksen_farki; seçim adimi (r10 - varsayilan) sabit ilk adim, kalan 2 faktor (sabir, hp) Shapley",
                secim=r6(sec.mean()), sira_A={"secim": r6(sec.mean()), "sabir": r6(dA_s.mean()), "hp": r6(dA_h.mean())},
                sira_B={"secim": r6(sec.mean()), "hp": r6(dB_h.mean()), "sabir": r6(dB_s.mean())},
                shapley={"secim": r6(sec.mean()), "sabir": r6(phi_s.mean()), "hp": r6(phi_h.mean())},
                paylar_shapley={"secim": r6(sec.mean() / tV), "sabir": r6(phi_s.mean() / tV), "hp": r6(phi_h.mean() / tV)} if tV else None,
                paylar_sira_A={"secim": r6(sec.mean() / tV), "sabir": r6(dA_s.mean() / tV), "hp": r6(dA_h.mean() / tV)} if tV else None,
                kaynak_idler=[f"EK.eksen_farki.{mod}.{km}.fark", f"S.esl.{KISA[mod + '-varsayilan-r10']}_eksi_ebeveyn.recall@10.fark"] + ids_A
                + [f"{base}.hp_once.delta_hp.{km}", f"{base}.hp_once.delta_sabir.{km}"],
                turetilmis="secim + phi_sabir + phi_hp = eksen farki (assert)", **kk)
            assert np.allclose(sec + phi_s + phi_h, topV, atol=3e-6)
        # 3 faktörlü (seçim × sabır × hp) tam Shapley: MRR@10 köşeleri oynatmayla gerekir; eğri içinde durmayan köşe varsa hesaplanamaz
        sans = []
        for s, P in zip(SEEDS, [prog(r) for r in r25]):
            if oynat(P, "valid_mrr@10", 25)[1] is None:
                sans.append(f"(MRR@10, sabir 25, varsayilan hp) s{s}")
        for s, P in zip(SEEDS, Pa):
            for p in (10, 25):
                if oynat(P, "valid_mrr@10", p)[1] is None:
                    sans.append(f"(MRR@10, sabir {p}, ayarli hp) s{s}")
        rec(f"SH.{mod}.uc_faktor_shapley", "uc_faktorlu_shapley_hesaplanabilir", MODEL_AD[mod + "-ayarli"], not sans, "", srcs(list(r25) + list(ra), "progress.jsonl"),
            "8 kose (secim olcutu x sabir x hp); MRR@10 koseleri s25 ve ayarli egrilerde oynatilir", sansurlu_koseler=sans,
            aciklama=("hesaplanabilir" if not sans else "hesaplanamaz: bazi MRR@10 koselerinde oynatma egri sonuna kadar durmuyor (secim bilinmiyor); "
                      "bu yuzden gercek varsayilan tabaninda secim adimi sabit ilk adim alinir (SH.<m>.vtaban.*)"), n=5, eksen="ters sira ayristirmasi")

    # ============================================================ (2b) hakem tur 2 Y4: sabır 10 oynatmasında ayarlı LightGCN − ayarlı BPR (eşleştirilmiş)
    # Yalnız defterdeki RP.<m>_ayarli.sabir10.<km>.s<seed> kayıtlarından (yeni koşum yok). Keşifsel; Holm ailesine girmez.
    for km in ["recall@10", "ndcg@10"]:
        ids_l = [f"RP.lightgcn_ayarli.sabir10.{km}.s{s}" for s in SEEDS]
        ids_b = [f"RP.bpr_ayarli.sabir10.{km}.s{s}" for s in SEEDS]
        KY = {k["id"]: k for k in g["KAYIT"]}
        vl = np.array([KY[i]["deger"] for i in ids_l]); vb = np.array([KY[i]["deger"] for i in ids_b])
        d = np.round(vl - vb, 6)
        lo, hi, se = ga(d); p = pt(d); tp, tpa, tpu, t90lo, t90hi = tost(d)
        rec(f"RP.esl.lightgcn_eksi_bpr_ayarli.sabir10.{km}.fark", f"esl_fark_{km}_oynatma", "LightGCN (ayarli) @ sabir 10 - BPR (ayarli) @ sabir 10 (oynatma)",
            r6(d.mean()), "", "evidence.json (turetilmis)", f"RP.lightgcn_ayarli.sabir10.{km}.s* - RP.bpr_ayarli.sabir10.{km}.s* (ayni tohum)",
            std=r6(d.std(ddof=1)), std_anlami="sd_fark", n=5, p_t=None if p is None else sig(p), ga95=[r6(lo), r6(hi)],
            tost_0008=sig(tp), tost_p_alt=sig(tpa), tost_p_ust=sig(tpu), ga90=[r6(t90lo), r6(t90hi)],
            pozitif_seed=int((d > 0).sum()), sifir_seed=int((d == 0).sum()), seed_degerleri=[float(x) for x in d], kaynak_idler=ids_l + ids_b,
            hesap="eslestirilmis (ayni tohum); p = scipy ttest_1samp(d); GA = ort +- t(0.975, 4) sd/sqrt(5); TOST +-0.008 (Schuirmann, df=4)",
            eksen="ters sira ayristirmasi (yeniden oynatma, ayarli egriler)", kanit_turu="yeniden oynatma (turetilmis)", aile="kesifsel (Holm ailesi disi)",
            uyari="yaklasik karsilastirma: ayarli yapilandirmalar sabir 25 ile secildi; sabir 10 oynatmasinda LightGCN aramasinin secimi 8. denemeden 3.'ye kayar "
                  "(RP.arama.lightgcn.sabir10.secilen_deneme), burada ise sabir 25 ile secilen yapilandirmanin egrisi oynatilir")

    # ============================================================ (6a) arama denemelerinde sabır 10 oynatması + kesik kuralı
    for mod in ["bpr", "neumf", "lightgcn"]:
        run, ej, _ = ARAMA[mod]
        tav = ej["epoch_tavani"]; L = ej["deneme_listesi"]
        ejsrc = rel(DWS / "runs" / run / "en_iyi.json")
        kw = dict(run_ids=[run], eksen="ayarli eksen arama (seed 2019 bolmesi)", veri_seti="ml-100k (seed-2019 bolmesi)")
        sk10, sk25, sans10 = {}, {}, []
        for x in L:
            P = prog(f"{run}/{x.get('dizin', 'denemeler/d%02d' % x['deneme_no'])}")
            s, st = oynat(P, "valid_recall@10", 25)
            assert P[s]["epoch"] == x["best_epoch"] and P[s]["valid_recall@10"] == x["valid_recall@10"] and len(P) == x["epoch_sayisi"], (mod, x["deneme_no"])
            assert (st is None) == (x["epoch_sayisi"] == tav), (mod, x["deneme_no"], st)
            sk25[x["deneme_no"]] = P[s]["valid_recall@10"]
            s, st = oynat(P, "valid_recall@10", 10)
            sk10[x["deneme_no"]] = P[s]["valid_recall@10"]
            if st is None:
                sans10.append(x["deneme_no"])
        sec25 = min(sk25, key=lambda k: (-sk25[k], k)); sec10 = min(sk10, key=lambda k: (-sk10[k], k))
        assert sec25 == ej["en_iyi_deneme_no"], (mod, sec25)
        ilk10_25 = min([k for k in sk25 if k <= 10], key=lambda k: (-sk25[k], k)); ilk10_10 = min([k for k in sk10 if k <= 10], key=lambda k: (-sk10[k], k))
        hp = lambda no: next(x["hp"] for x in L if x["deneme_no"] == no)
        rec(f"RP.arama.{mod}.sabir10.secilen_deneme", "sabir10_oynatmasinda_secilen_deneme", f"arama-{mod}", sec10, "", ejsrc + ";" + rel(DWS / "runs" / run / "denemeler"),
            "denemeler/dNN/progress.jsonl uzerinde recbole_oynat(valid_recall@10, sabir=10); argmax, esitlikte kucuk deneme_no", skor_s2019=sk10[sec10], hp=hp(sec10),
            gercek_secim=sec25, gercek_skor_s2019=sk25[sec25], ayni_secim=(sec10 == sec25), skorlar_sabir10={str(k): v for k, v in sorted(sk10.items())},
            sansurlu_deneme_sabir10=sans10, ilk10_secim_sabir10=ilk10_10, ilk10_secim_sabir25=ilk10_25, ilk10_skor_sabir10=sk10[ilk10_10],
            uyari="yalniz ayni 20 oneri arasinda yeniden secim: d01-d10 rastgele baslangic (skordan bagimsiz), d11-d20 TPE onerileri sabir 25 skorlarina kosullu; "
                  "sabir 10 ile kosulmus bir arama farkli d11-d20 onerirdi", **kw)
        # kesik kuralı v1 (tavan-10) ve v2-tutarlı (tavan-25); sabır tetiklenmeden tavanda biten (kesin sağdan sansür)
        v1 = [x["deneme_no"] for x in L if x["epoch_sayisi"] == tav and x["best_epoch"] >= tav - 10]
        assert len(v1) == ej["kesik_deneme"] and v1 == [x["deneme_no"] for x in L if x.get("kesik")], (mod, v1)
        v2 = [x["deneme_no"] for x in L if x["epoch_sayisi"] == tav and x["best_epoch"] >= tav - 25]
        tam = [x["deneme_no"] for x in L if x["epoch_sayisi"] == tav]
        for ad, lst, kural in [("kesik_v1", v1, f"epoch_sayisi == {tav} ve best_epoch >= {tav - 10} (arama_kos.py:323, v1 sabir 10'a gore)"),
                               ("kesik_v2tutarli", v2, f"epoch_sayisi == {tav} ve best_epoch >= {tav - 25} (v2 sabir 25 ile tutarli esik)")]:
            rec(f"KS.{mod}.{ad}", "kesik_deneme_sayisi", f"arama-{mod}", len(lst), "deneme", ejsrc, f"deneme_listesi[{kural}]", deneme_no=lst,
                oran=r6(len(lst) / len(L)), arama_kesik=(len(lst) / len(L) > 0.5), n_deneme=len(L), kural=kural, **kw)
        rec(f"KS.{mod}.sabir_tetiklenmeyen", "epoch_tavaninda_biten_deneme_sayisi", f"arama-{mod}", len(tam), "deneme", ejsrc, f"deneme_listesi[epoch_sayisi == {tav}]",
            deneme_no=tam, best_epoch=[x["best_epoch"] for x in L if x["deneme_no"] in tam], valid_recall_s2019=[x["valid_recall@10"] for x in L if x["deneme_no"] in tam],
            tanim=f"sabir 25 ile dogal durma best_epoch + 26 <= {tav - 1} gerektirir -> best_epoch >= {tav - 26} ve tavanda biten deneme kesin saga sansurludur",
            **kw)
        skor = {x["deneme_no"]: x["valid_recall@10"] for x in L}
        sec = ej["en_iyi_deneme_no"]
        if tam:
            bs = min(tam, key=lambda k: (-skor[k], k))
            rec(f"KS.{mod}.secilen_eksi_en_iyi_sansurlu", "secilen_skor_eksi_en_iyi_sansurlu_skor", f"arama-{mod}", r6(skor[sec] - skor[bs]), "", ejsrc,
                f"deneme_listesi: d{sec:02d} valid_recall@10 - d{bs:02d} (sabir tetiklenmeden tavanda biten en iyi)", secilen=sec, secilen_skor=skor[sec],
                en_iyi_sansurlu=bs, en_iyi_sansurlu_skor=skor[bs], en_iyi_sansurlu_best_epoch=next(x["best_epoch"] for x in L if x["deneme_no"] == bs),
                secilen_sansurlu=(sec in tam), turetilmis="fark", **kw)
        else:
            rec(f"KS.{mod}.secilen_eksi_en_iyi_sansurlu", "secilen_skor_eksi_en_iyi_sansurlu_skor", f"arama-{mod}", None, "", ejsrc,
                "deneme_listesi: tavanda biten deneme yok", aciklama="sansurlu deneme yok -> fark tanimsiz", **kw)
        v = np.array(sorted(skor.values()))
        rec(f"KS.{mod}.s2019_skor_dagilimi", "arama_denemeleri_s2019_valid_recall@10", f"arama-{mod}", [float(v.min()), float(v.max())], "", ejsrc,
            "deneme_listesi[*].valid_recall@10 (20 deneme): [min, max]", medyan=r6(np.median(v)), n=len(v), **kw)

    # ============================================================ (3)+(4) istatistik: GA, Holm, TOST; bağımsız tohum alt kümesi
    ANA = ([(f"EK.varsayilan.{k}_eksi_bpr", m) for m in ["recall@10", "ndcg@10"] for k in ["itemknn", "neumf", "lightgcn"]]
           + [(f"EK.ayarli.{k}_ayarli_eksi_lightgcn_ayarli", m) for m in ["recall@10", "ndcg@10"] for k in ["bpr", "itemknn", "neumf"]]
           + [(f"P.esl.{m}_s25_eksi_r10", "recall@10") for m in ["bpr", "neumf", "lightgcn"]]
           + [(f"S.esl.{k}_r10_eksi_ebeveyn", "recall@10") for k in ["bpr", "lightgcn", "neumf"]]
           + [(f"A.esl.{k}_ayarli_eksi_kart_ebeveyn", "recall@10") for k in ["bpr", "itemknn", "neumf"]]
           + [("A.esl.lightgcn_ayarli_eksi_r10", "recall@10")])
    GENIS = ANA + ([(f"A.esl.{m}_ayarli_eksi_s25", "recall@10") for m in ["bpr", "neumf", "lightgcn"]]
                   + [(f"EK.eksen_farki.{m}", "recall@10") for m in ["bpr", "itemknn", "neumf", "lightgcn"]]
                   + [("P.esl.lightgcn_s25_eksi_bpr_s25", "recall@10")])
    KART_ESLEME = {"EK.varsayilan.itemknn_eksi_bpr|recall@10": "H01", "EK.varsayilan.neumf_eksi_bpr|recall@10": "H02", "EK.varsayilan.lightgcn_eksi_bpr|recall@10": "H03",
                   "S.esl.bpr_r10_eksi_ebeveyn|recall@10": "H04", "S.esl.lightgcn_r10_eksi_ebeveyn|recall@10": "H05", "S.esl.neumf_r10_eksi_ebeveyn|recall@10": "H06",
                   "A.esl.bpr_ayarli_eksi_kart_ebeveyn|recall@10": "H07", "A.esl.itemknn_ayarli_eksi_kart_ebeveyn|recall@10": "H08",
                   "A.esl.neumf_ayarli_eksi_kart_ebeveyn|recall@10": "H09", "A.esl.lightgcn_ayarli_eksi_r10|recall@10": "H10"}
    assert len(set(ANA)) == len(ANA) == 22 and len(set(GENIS)) == len(GENIS) == 30

    def holm(ps):
        o = sorted(range(len(ps)), key=lambda i: ps[i]); m = len(ps); adj = [0.0] * m; run_max = 0.0
        for r, i in enumerate(o):
            run_max = max(run_max, min(1.0, (m - r) * ps[i])); adj[i] = run_max
        return adj

    P5 = {}
    for base, m in GENIS:
        d = dizi(base, m)
        P5[(base, m)] = (d, capraz(base, m, d), pt(d))
    for aile, uyeler, tanim in [
        ("ana", ANA, "birincil karar ailesi (22 test): eksen ici kiyaslar (varsayilan: ItemKNN/NeuMF/LightGCN - BPR; ayarli: BPR/ItemKNN/NeuMF - LightGCN-ayarli; "
                     "Recall@10 ve NDCG@10) + sabir kollari (s25 - r10, R@10) + H kartlari H04-H10 (R@10; H01-H03 eksen ici varsayilan R@10 ile ayni test, bir kez sayilir)"),
        ("genis", GENIS, "duyarlilik ailesi (30 test): ana aile + Delta_hp (ayarli - s25, 3) + eksen farki (ayarli - varsayilan, 4) + LightGCN s25 - BPR s25")]:
        ps = [P5[u][2] for u in uyeler]
        adj = holm(ps)
        rec(f"ST.aile.{aile}", "holm_ailesi", "-", len(uyeler), "test", "evidence.json (turetilmis)", tanim,
            uyeler=[f"{b}.{m}" for b, m in uyeler], alfa=0.05, hesap="Holm (1979) adim-adim: p_(i) * (m-i+1), kumulatif maksimum, 1 ile kirpilir",
            ret_sayisi=int(sum(a < 0.05 for a in adj)), ham_ret_sayisi=int(sum(p < 0.05 for p in ps)), eksen="istatistik (hakem O8)")
        for (b, m), a, p in zip(uyeler, adj, ps):
            rec(f"ST.{b}.{m}.p_holm_{aile}", f"holm_duzeltilmis_p_{m}", CMP[b][2], sig(a), "", "evidence.json (turetilmis)",
                f"ST.aile.{aile} uzerinde Holm; ham p = {b}.{m}.p_t", ham_p=sig(p), aile_boyutu=len(uyeler), anlamli_005=bool(a < 0.05),
                kart=KART_ESLEME.get(f"{b}|{m}"), kaynak_idler=[f"{b}.{m}.p_t", f"ST.aile.{aile}"], eksen="istatistik (hakem O8)")
    for (b, m), (d, ids, p) in P5.items():
        lo, hi, se = ga(d)
        rec(f"ST.{b}.{m}.ga95", f"esl_fark_ga95_{m}", CMP[b][2], [r6(lo), r6(hi)], "", srcs(list(CMP[b][0]) + list(CMP[b][1])),
            f"metrics.valid_{m}: cocuk - referans (ayni tohum), n=5", ort=r6(d.mean()), se=r6(se), df=4, t_kritik=r6(tkr(4)),
            hesap="ort +- t(0.975, df=4) * sd/sqrt(5); fark = kayit .fark ile ayni (assert)", kaynak_idler=ids, eksen="istatistik (hakem O1)")
    TOST_LISTE = [("A.esl.lightgcn_ayarli_eksi_bpr_ayarli", "recall@10"), ("A.esl.lightgcn_ayarli_eksi_bpr_ayarli", "ndcg@10"),
                  ("A.esl.lightgcn_ayarli_eksi_s25", "recall@10"), ("A.esl.lightgcn_ayarli_eksi_s25", "ndcg@10"),
                  ("EK.varsayilan.lightgcn_eksi_bpr", "recall@10"), ("EK.varsayilan.itemknn_eksi_bpr", "recall@10"), ("EK.varsayilan.neumf_eksi_bpr", "recall@10"),
                  ("P.esl.bpr_s25_eksi_r10", "recall@10"), ("P.esl.neumf_s25_eksi_r10", "recall@10")]
    for b, m in TOST_LISTE:
        d = dizi(b, m); ids = capraz(b, m, d)
        if (b, m) not in P5:
            lo95, hi95, _ = ga(d)
            rec(f"ST.{b}.{m}.ga95", f"esl_fark_ga95_{m}", CMP[b][2], [r6(lo95), r6(hi95)], "", srcs(list(CMP[b][0]) + list(CMP[b][1])),
                f"metrics.valid_{m}: cocuk - referans (ayni tohum), n=5", ort=r6(d.mean()), se=r6(d.std(ddof=1) / math.sqrt(5)), df=4, t_kritik=r6(tkr(4)),
                hesap="ort +- t(0.975, df=4) * sd/sqrt(5)", kaynak_idler=ids, eksen="istatistik (hakem O1)")
        p, pa, pu, lo, hi = tost(d)
        rec(f"ST.{b}.{m}.tost_0008", f"tost_p_{m}", CMP[b][2], sig(p), "", srcs(list(CMP[b][0]) + list(CMP[b][1])),
            f"metrics.valid_{m}: cocuk - referans (ayni tohum), n=5, esdegerlik siniri +-{ESIK_ESDEGER}", p_alt=sig(pa), p_ust=sig(pu), ga90=[r6(lo), r6(hi)],
            esdeger_005=bool(p < 0.05), esik=ESIK_ESDEGER, ort=r6(d.mean()), df=4,
            esik_kaynagi="on-kayitli kart esigi |Delta|<0.008 'esdeger' (DWS/hipotezler/H0x.md Oldurme kurali; yontem.tex Hipotez kartlari)",
            hesap="TOST (Schuirmann): iki tek yonlu t (df=4); p = max(p_alt, p_ust); esdegerlik <=> %90 GA (+-0.008) icinde",
            kaynak_idler=ids, eksen="istatistik (hakem O1)")
    # bağımsız tohum alt kümesi (s2022–2024)
    idx = [SEEDS.index(s) for s in BAGIMSIZ]
    BT_LISTE = ([(f"P.esl.{m}_s25_eksi_r10", "recall@10") for m in ["bpr", "neumf", "lightgcn"]]
                + [(f"EK.ayarli.{k}_ayarli_eksi_lightgcn_ayarli", m) for m in ["recall@10", "ndcg@10"] for k in ["bpr", "itemknn", "neumf"]]
                + [("A.esl.lightgcn_ayarli_eksi_bpr_ayarli", "recall@10"), ("A.esl.lightgcn_ayarli_eksi_bpr_ayarli", "ndcg@10")]
                + [(f"A.esl.{m}_ayarli_eksi_s25", "recall@10") for m in ["bpr", "neumf", "lightgcn"]]
                + [(f"A.esl.{k}_ayarli_eksi_kart_ebeveyn", "recall@10") for k in ["bpr", "itemknn", "neumf"]] + [("A.esl.lightgcn_ayarli_eksi_r10", "recall@10")]
                + [(f"EK.eksen_farki.{m}", "recall@10") for m in ["bpr", "itemknn", "neumf", "lightgcn"]])
    BT_UYARI = ("n=3 (df=2): t-testi dusuk gucludur ve %95 GA genistir (t kritik 4.30); isaret tutarliligi (x/3) ana bilgidir. Tohum 2020/2021 sabir 25 kararindan "
                "once teshis egrileriyle gorulmustu (hakem B1); bu alt kume bagimsiz teyittir.")
    for b, m in BT_LISTE:
        d5 = dizi(b, m); capraz(b, m, d5); d = d5[idx]
        lo, hi, se = ga(d); p = pt(d)
        rec(f"BT.{b}.{m}.fark", f"esl_fark_{m}_bagimsiz_tohum", CMP[b][2], r6(d.mean()), "",
            ";".join(rel(DWS / "runs" / r / ".done") for i in idx for r in (CMP[b][0][i], CMP[b][1][i])), f"metrics.valid_{m}: cocuk - referans, tohum 2022-2024",
            std=r6(d.std(ddof=1)), n=3, seedler=BAGIMSIZ, seed_degerleri=[float(x) for x in d], pozitif_seed=int((d > 0).sum()), sifir_seed=int((d == 0).sum()),
            p_t=None if p is None else sig(p), ga95=[r6(lo), r6(hi)], df=2, tum5_fark=r6(d5.mean()), kaynak_idler=[f"{b}.{m}.fark"], uyari=BT_UYARI,
            hesap="ttest_1samp(d) n=3; GA ort +- t(0.975,2) sd/sqrt(3)", eksen="bagimsiz tohum alt kumesi (hakem B1)")
    for mod in ["bpr", "neumf", "lightgcn"]:
        for nm in ["sabir", "hp"]:
            d = SHAP[mod]["recall@10"]["phi_s" if nm == "sabir" else "phi_h"][idx]
            lo, hi, se = ga(d); p = pt(d)
            rec(f"BT.SH.{mod}.r10taban.shapley.{nm}.recall@10", "shapley_payi_recall@10_bagimsiz_tohum", MODEL_AD[mod + "-ayarli"], r6(d.mean()), "",
                "evidence.json (turetilmis)", f"SH.{mod}.r10taban.shapley.{nm}.recall@10 tohum 2022-2024", std=r6(d.std(ddof=1)), n=3, seedler=BAGIMSIZ,
                seed_degerleri=[float(x) for x in d], pozitif_seed=int((d > 0).sum()), p_t=None if p is None else sig(p), ga95=[r6(lo), r6(hi)], df=2,
                kaynak_idler=[f"SH.{mod}.r10taban.shapley.{nm}.recall@10"], uyari=BT_UYARI, eksen="bagimsiz tohum alt kumesi (hakem B1)")

    # ============================================================ (5) NDCG/Recall ayrışması: ayarlı LightGCN − BPR, aktivite alt grupları
    la, ba = T3["lightgcn-ayarli"][1], T3["bpr-ayarli"][1]
    GR = ["dusuk", "orta", "yuksek"]
    acc = {m: {g_: {"d": [], "w": [], "c": [], "ml": [], "mb": []} for g_ in GR} for m in ["ndcg@10", "recall@10"]}
    tot = {m: [] for m in ["ndcg@10", "recall@10"]}
    ek = {"ilk_isabet_l": [], "ilk_isabet_b": [], "isabet_l": [], "isabet_b": [], "daha_cok": [], "daha_az": [], "esit": [], "gt10": {g_: [] for g_ in GR},
          "nvalid": {g_: [] for g_ in GR}}

    def pu_oku(run):
        with open(DWS / "runs" / run / "per_user_valid.csv", encoding="utf-8") as f:
            return {r["user_id"]: r for r in csv.DictReader(f)}

    def ilk_isabet(run):
        o = {}
        with open(DWS / "runs" / run / "preds_valid_top10.csv", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if int(r["hit"]) and r["user_id"] not in o:
                    o[r["user_id"]] = int(r["rank"])
                elif int(r["hit"]):
                    o[r["user_id"]] = min(o[r["user_id"]], int(r["rank"]))
        return o

    for s, a, b in zip(SEEDS, la, ba):
        A_, B_ = pu_oku(a), pu_oku(b)
        assert set(A_) == set(B_) and all(A_[u]["n_train"] == B_[u]["n_train"] and A_[u]["n_valid"] == B_[u]["n_valid"] for u in A_), s
        us = sorted(A_, key=int)
        nt = np.array([int(A_[u]["n_train"]) for u in us]); nv = np.array([int(A_[u]["n_valid"]) for u in us])
        q1, q2 = np.quantile(nt, [1 / 3, 2 / 3])
        for r in (a, b):
            ag = done(r)["metrics"]["alt_grup"]
            assert ag["aktivite_esik1_n_train"] == float(q1) and ag["aktivite_esik2_n_train"] == float(q2), (r, q1, q2)
        mask = {"dusuk": nt <= q1, "orta": (nt > q1) & (nt <= q2), "yuksek": nt > q2}
        for m in ["ndcg@10", "recall@10"]:
            xl = np.array([float(A_[u][m]) for u in us]); xb = np.array([float(B_[u][m]) for u in us])
            dd = xl - xb
            tot[m].append(dd.mean())
            assert abs(dd.mean() - (mget(a, "valid_" + m) - mget(b, "valid_" + m))) < 1.2e-4, (s, m)  # .done 4 hane yuvarlı
            if m == "recall@10":
                for g_ in GR:
                    assert abs(xl[mask[g_]].mean() - done(a)["metrics"]["alt_grup"][f"valid_recall@10_aktivite_{g_}"]) < 1e-6
            for g_ in GR:
                w = mask[g_].mean(); dg = dd[mask[g_]].mean()
                acc[m][g_]["d"].append(dg); acc[m][g_]["w"].append(w); acc[m][g_]["c"].append(w * dg)
                acc[m][g_]["ml"].append(xl[mask[g_]].mean()); acc[m][g_]["mb"].append(xb[mask[g_]].mean())
            assert abs(sum(acc[m][g_]["c"][-1] for g_ in GR) - dd.mean()) < 1e-9
        hl = np.array([round(float(A_[u]["precision@10"]) * 10) for u in us]); hb = np.array([round(float(B_[u]["precision@10"]) * 10) for u in us])
        ek["isabet_l"].append(hl.mean()); ek["isabet_b"].append(hb.mean())
        ek["daha_cok"].append(float((hl > hb).mean())); ek["daha_az"].append(float((hl < hb).mean())); ek["esit"].append(float((hl == hb).mean()))
        IL, IB = ilk_isabet(a), ilk_isabet(b)
        ortak = sorted(set(IL) & set(IB), key=int)
        ek["ilk_isabet_l"].append(np.mean([IL[u] for u in ortak])); ek["ilk_isabet_b"].append(np.mean([IB[u] for u in ortak]))
        for g_ in GR:
            ek["gt10"][g_].append(float((nv[mask[g_]] > 10).mean())); ek["nvalid"][g_].append(float(nv[mask[g_]].mean()))
    nsrc = ";".join(rel(DWS / "runs" / r / "per_user_valid.csv") for r in list(la) + list(ba))
    kw = dict(run_ids=list(la) + list(ba), eksen="NDCG/Recall ayrismasi (ayarli LightGCN - ayarli BPR, hakem O2)",
              tanim="aktivite gruplari rakip_kos.py ile ayni: n_train tersilleri q1,q2 = np.quantile(n_train,[1/3,2/3]); dusuk <= q1 < orta <= q2 < yuksek (esikler .done alt_grup ile assert)")
    base = "ND.ayarli.lightgcn_eksi_bpr"
    for m in ["ndcg@10", "recall@10"]:
        T = np.array(tot[m])
        rec(f"{base}.{m}.peruser_fark", f"esl_fark_{m}_kullanici_bazli", "LightGCN (ayarli) - BPR (ayarli)", r6(T.mean()), "", nsrc,
            "per_user_valid.csv: kullanici ortalamasi farki, 5 tohum ortalamasi", std=r6(T.std(ddof=1)), n=5, kaynak_idler=[f"A.esl.lightgcn_ayarli_eksi_bpr_ayarli.{m}.fark"],
            aciklama=".done (4 hane) farkiyla |fark| < 1.2e-4 (assert)", **kw)
        for g_ in GR:
            d = np.array(acc[m][g_]["d"]); c = np.array(acc[m][g_]["c"]); w = np.array(acc[m][g_]["w"])
            p = pt(np.round(d, 9))
            rec(f"{base}.{m}.altgrup.{g_}.fark", f"esl_fark_{m}_aktivite_{g_}", "LightGCN (ayarli) - BPR (ayarli)", r6(d.mean()), "", nsrc,
                f"per_user_valid.csv, aktivite grubu {g_}: grup ortalamasi farki, 5 tohum", std=r6(d.std(ddof=1)), n=5, p_t=None if p is None else sig(p),
                pozitif_seed=int((d > 0).sum()), seed_degerleri=[r6(x) for x in d], lightgcn_ort=r6(np.mean(acc[m][g_]["ml"])), bpr_ort=r6(np.mean(acc[m][g_]["mb"])),
                hesap="eslestirilmis t (tohum duzeyi, n=5)", **kw)
            rec(f"{base}.{m}.altgrup.{g_}.katki", f"fark_katkisi_{m}_aktivite_{g_}", "LightGCN (ayarli) - BPR (ayarli)", r6(c.mean()), "", nsrc,
                f"katki = (grup kullanici payi) x (grup farki); toplam fark = sum(katki) (assert)", std=r6(c.std(ddof=1)), n=5, grup_payi=r6(w.mean()),
                katki_payi=r6(c.mean() / T.mean()) if T.mean() else None, seed_degerleri=[r6(x) for x in c], turetilmis="w_g * Delta_g", **kw)
    for g_ in GR:
        rec(f"ND.altgrup.{g_}.nvalid_gt10_payi", "n_valid_10dan_buyuk_kullanici_payi", "-", r6(np.mean(ek["gt10"][g_])), "oran", nsrc,
            f"per_user_valid.csv n_valid > 10 (IDCG@10 kesilir, Recall paydasi > 10), aktivite grubu {g_}, 5 tohum ort.", n=5, n_valid_ort=r6(np.mean(ek["nvalid"][g_])),
            seed_degerleri=[r6(x) for x in ek["gt10"][g_]], **kw)
    for m in ["mrr@10", "hit@10", "precision@10"]:
        c = np.array([mget(r, "valid_" + m) for r in la]); e = np.array([mget(r, "valid_" + m) for r in ba]); d = np.round(c - e, 6)
        lo, hi, se = ga(d); p = pt(d)
        rec(f"{base}.{m}.fark", f"esl_fark_{m}", "LightGCN (ayarli) - BPR (ayarli)", r6(d.mean()), "", srcs(list(la) + list(ba)),
            f"metrics.valid_{m}: cocuk - referans, ayni tohum", std=r6(d.std(ddof=1)), n=5, std_anlami="sd_fark", p_t=None if p is None else sig(p), ga95=[r6(lo), r6(hi)],
            pozitif_seed=int((d > 0).sum()), seed_degerleri=[float(x) for x in d], lightgcn_ort=r6(c.mean()), bpr_ort=r6(e.mean()),
            hesap="eslestirilmis t (ttest_1samp(d)), n=5", **{**kw, "run_ids": list(la) + list(ba)})
    il, ib = np.array(ek["ilk_isabet_l"]), np.array(ek["ilk_isabet_b"]); d = il - ib; p = pt(np.round(d, 9))
    psrc = ";".join(rel(DWS / "runs" / r / "preds_valid_top10.csv") for r in list(la) + list(ba))
    rec(f"{base}.ilk_isabet_sirasi.fark", "ilk_isabet_sirasi_farki", "LightGCN (ayarli) - BPR (ayarli)", r6(d.mean()), "sira", psrc,
        "preds_valid_top10.csv: iki modelde de >= 1 isabet alan kullanicilarda ilk isabetin sirasi (1-10) ortalamasi; dusuk = iyi", std=r6(d.std(ddof=1)), n=5,
        p_t=None if p is None else sig(p), lightgcn_ort=r6(il.mean()), bpr_ort=r6(ib.mean()), seed_degerleri=[r6(x) for x in d], yon="dusuk", **kw)
    hl, hb = np.array(ek["isabet_l"]), np.array(ek["isabet_b"]); d = hl - hb; p = pt(np.round(d, 9))
    rec(f"{base}.isabet_sayisi.fark", "kullanici_basina_isabet_sayisi_farki", "LightGCN (ayarli) - BPR (ayarli)", r6(d.mean()), "isabet/kullanici", nsrc,
        "per_user_valid.csv: round(10 x precision@10) = top-10'daki isabet sayisi, kullanici ortalamasi", std=r6(d.std(ddof=1)), n=5, p_t=None if p is None else sig(p),
        lightgcn_ort=r6(hl.mean()), bpr_ort=r6(hb.mean()), daha_cok_isabet_payi=r6(np.mean(ek["daha_cok"])), daha_az_isabet_payi=r6(np.mean(ek["daha_az"])),
        esit_isabet_payi=r6(np.mean(ek["esit"])), seed_degerleri=[r6(x) for x in d], **kw)

    # ============================================================ (7) kaynaksız sayılar: LIT.* (literatür) ve D.* (veri/yazılım)
    LC = DWS / "notlar" / "literatur-cipa.md"
    lc = LC.read_text(encoding="utf-8").splitlines()

    def satir_bul(lines, *parcalar, bas=0):
        hits = [i for i, l in enumerate(lines) if i >= bas and all(p_ in l for p_ in parcalar)]
        assert hits, parcalar
        return hits[0]

    i_qs = satir_bul(lc, "| test |", "0.2523"); i_rd = satir_bul(lc, "| test |", "0.2368")
    for ad, i, atif, v in [("quickstart", i_qs, "recbole_2025_quickstart", 0.2523), ("readme", i_rd, "recbole_2025_v121", 0.2368)]:
        cell = lc[i].split("|")[2].strip().strip("*")
        assert abs(float(cell) - v) < 1e-12, (ad, cell)
        rec(f"LIT.bpr.{ad}.test_recall@10", "literatur_test_recall@10", "BPR (RecBole resmi gunluk)", v, "", rel(LC), f"satir {i + 1}, 'test' satiri, Recall@10 sutunu",
            kaynak="literatur", atif=atif, kosul="RecBole resmi BPR ml-100k gunlugu, RS 8:1:1 RO full, seed 2020, tek kosum",
            not_="literatur TEST degeri; kendi test olcumumuz DEGIL (test kilidiyle ilgisiz); yalniz replikasyon toleransinin dayanagi olarak anilir")
    rec("LIT.bpr.test_recall@10_farki", "literatur_test_recall@10_farki", "BPR (RecBole resmi gunlukler)", r6(0.2523 - 0.2368), "", rel(LC),
        f"satir {i_qs + 1} - satir {i_rd + 1}; ayrica satir {satir_bul(lc, '0.0155') + 1} ('fark 0.0155, turetilmis')", kaynak="literatur",
        atif="recbole_2025_quickstart;recbole_2025_v121", turetilmis="0.2523 - 0.2368", kaynak_idler=["LIT.bpr.quickstart.test_recall@10", "LIT.bpr.readme.test_recall@10"],
        aciklama="replikasyon toleransi +-0.015 bu farka dayanir (L.replikasyon.tolerans)")
    iy = satir_bul(lc, "**Bu sonucu üreten konfigürasyon (`test.yaml`")
    for anahtar, ad in [("epochs:", "epochs"), ("train_batch_size:", "train_batch_size")]:
        i = satir_bul(lc, anahtar, bas=iy)
        rec(f"LIT.bpr.quickstart.testyaml.{ad}", f"quickstart_test_yaml_{ad}", "BPR (RecBole quick-start test.yaml)", int(lc[i].split(":", 1)[1].strip()),
            "epoch" if ad == "epochs" else "etkilesim", rel(LC), f"satir {i + 1} (test.yaml blogu, satir {iy + 1}'den sonra)", kaynak="literatur", atif="recbole_2025_quickstart",
            aciklama="replikasyon kolu yapilandirmasi (yontem.tex Rakip replikasyon kapisi); saf varsayilan: epochs 300, train_batch_size 2048")
    LM = MWS / "notes" / "literature.md"; lm = LM.read_text(encoding="utf-8").splitlines()
    i = satir_bul(lm, "Anelli ve ark. (2022) eşit, sistematik TPE ayarıyla 10 algoritmayı")
    rec("LIT.anelli2022.algoritma_sayisi", "algoritma_sayisi", "anelli_2022_quest", 10, "algoritma", "notes/literature.md", f"satir {i + 1}", kaynak="literatur",
        atif="anelli_2022_quest", veri_seti="literatur (ayni kosulda URETILMEDI)")
    CA = MWS / "notes" / "citation-audit.md"; ca = CA.read_text(encoding="utf-8").splitlines()
    lrel = lambda p_: "notes/" + p_.name
    LITL = [
        ("dacrema2019.incelenen_yontem", 18, "yontem", "dacrema_2019_progress", (lm, LM, ("[dacrema_2019_progress]", "18 nöral yöntem"))),
        ("dacrema2019.yeniden_uretilen", 7, "yontem", "dacrema_2019_progress", (lm, LM, ("[dacrema_2019_progress]", "Yalnız 7'si"))),
        ("dacrema2019.gecilen", 6, "yontem", "dacrema_2019_progress", (lm, LM, ("[dacrema_2019_progress]", "6'sını"))),
        ("dacrema2021.yeniden_uretilebilir", 12, "yontem", "dacrema_2021_troubling", (lm, LM, ("[dacrema_2021_troubling]", "12 yeniden"))),
        ("dacrema2021.gecilen", 11, "yontem", "dacrema_2021_troubling", (lm, LM, ("[dacrema_2021_troubling]", "11'ini"))),
        ("anelli2022.deneme_alt", 20, "deneme", "anelli_2022_quest", (lm, LM, ("[anelli_2022_quest]", "**20–50**"))),
        ("anelli2022.deneme_ust", 50, "deneme", "anelli_2022_quest", (lm, LM, ("[anelli_2022_quest]", "**20–50**"))),
        ("anelli2022.ml1m.itemknn.ndcg@10", 0.292, "", "anelli_2022_quest", (lm, LM, ("[anelli_2022_quest]", "ItemKNN 0.292/0.163"))),
        ("anelli2022.ml1m.itemknn.recall@10", 0.163, "", "anelli_2022_quest", (lm, LM, ("[anelli_2022_quest]", "ItemKNN 0.292/0.163"))),
        ("anelli2022.ml1m.neumf.ndcg@10", 0.277, "", "anelli_2022_quest", (lm, LM, ("[anelli_2022_quest]", "NeuMF 0.277/0.157"))),
        ("anelli2022.ml1m.neumf.recall@10", 0.157, "", "anelli_2022_quest", (lm, LM, ("[anelli_2022_quest]", "NeuMF 0.277/0.157"))),
        ("anelli2022.ml1m.bpr.ndcg@10", 0.275, "", "anelli_2022_quest", (lm, LM, ("[anelli_2022_quest]", "BPRMF 0.275/0.166"))),
        ("anelli2022.ml1m.bpr.recall@10", 0.166, "", "anelli_2022_quest", (lm, LM, ("[anelli_2022_quest]", "BPRMF 0.275/0.166"))),
        ("shehzad2023.incelenen_makale", 21, "makale", "shehzad_2023_winner", (ca, CA, ("shehzad_2023_winner", "two papers among the 21"))),
        ("shehzad2023.tam_raporlayan", 2, "makale", "shehzad_2023_winner", (ca, CA, ("shehzad_2023_winner", "two papers among the 21"))),
        ("milogradskii2024.bpr_fark_ust", 0.50, "oran", "milogradskii_2024_bpr", (ca, CA, ("milogradskii_2024_bpr", "up to 50%"))),
        ("wegmeth2023.incelenen_makale", 39, "makale", "wegmeth_2023_seeds", (ca, CA, ("wegmeth_2023_seeds", "39 full papers"))),
        ("wegmeth2023.cok_tohumlu", 5, "makale", "wegmeth_2023_seeds", (ca, CA, ("wegmeth_2023_seeds", "only five papers"))),
        ("schmidt2024.ilk_ndcg_farki", 0.18, "oran", "schmidt_2024_itemknn", (ca, CA, ("schmidt_2024_itemknn", "%18 yüksek"))),
        ("schmidt2024.hizali.recbole_ndcg", 0.2674, "", "schmidt_2024_itemknn", (ca, CA, ("schmidt_2024_itemknn", "0.2674/0.2540"))),
        ("schmidt2024.hizali.lenskit_ndcg", 0.2540, "", "schmidt_2024_itemknn", (ca, CA, ("schmidt_2024_itemknn", "0.2674/0.2540"))),
        ("berling2025.kesilme_iterasyon_alt", 10, "iterasyon", "berling_2025_defaults", (ca, CA, ("berling_2025_defaults", "10–12 iterations"))),
        ("berling2025.kesilme_iterasyon_ust", 12, "iterasyon", "berling_2025_defaults", (ca, CA, ("berling_2025_defaults", "10–12 iterations"))),
        ("berling2025.recbole_surumu", "1.2.0", "", "berling_2025_defaults", (ca, CA, ("berling_2025_defaults", "using RecBole version 1.2.0"))),
    ]
    for ad, v, birim, atif, (lines, path, parcalar) in LITL:
        i = satir_bul(lines, *parcalar)
        rec(f"LIT.{ad}", ad.split(".", 1)[1], atif, v, birim, lrel(path), f"satir {i + 1} ({' / '.join(parcalar)})", kaynak="literatur", atif=atif,
            veri_seti="literatur (ayni kosulda URETILMEDI)", dogrulama=("notes/citation-audit.md (tam metin/ozet teyidi)" if path == LM else "notes/citation-audit.md tam metin alintisi"),
            not_="ilgili_calismalar.tex; kendi olcumlerimizle ayni tabloda sayisal karsilastirma olarak KONMAZ")
    rec("LIT.schmidt2024.hizali_goreli_fark", "hizali_ndcg_goreli_fark", "schmidt_2024_itemknn", r6((0.2674 - 0.2540) / 0.2540), "oran", "notes/citation-audit.md",
        f"satir {satir_bul(ca, 'schmidt_2024_itemknn', '0.2674/0.2540') + 1}", kaynak="literatur", atif="schmidt_2024_itemknn",
        turetilmis="(0.2674 - 0.2540) / 0.2540", kaynak_idler=["LIT.schmidt2024.hizali.recbole_ndcg", "LIT.schmidt2024.hizali.lenskit_ndcg"],
        uyari="kaynak yuzde VERMIYOR (citation-audit O3): metindeki '~%5' turetilmistir; ham degerler (0.2674 / 0.2540) yazilmali ya da 'turetilmis' denmeli")
    DMD = DWS / "data" / "data_manifest.md"; dmd = DMD.read_text(encoding="utf-8").splitlines()
    i = satir_bul(dmd, "0,0526", "0,01/0,19")
    rec("D.seed_ciftleri_test_jaccard.bagimsiz_beklenen", "bagimsiz_rastgele_yuzde10_secim_beklenen_jaccard", "-", r6(0.01 / 0.19), "", rel(DMD), f"satir {i + 1}",
        turetilmis="p^2 / (2p - p^2), p = 0.1 (her ogenin iki bagimsiz %10 secime birlikte girme olasiligi p^2; birlesim 2p - p^2) = 0.01/0.19",
        aciklama="yontem.tex 'yaklasik 0.0526'; olculen ortalama D.seed_ciftleri_test_jaccard.ortalama")
    RB = DWS / "env" / "recbole" / "rakip_butunluk.json"; rb = json.loads(RB.read_text(encoding="utf-8"))
    assert rb["record"]["denetlenen"] == rb["record"]["wheel_record_dosya"] and not rb["record"]["degismis"] and not rb["record"]["eksik"]
    rec("D.yazilim.record_dosya_sayisi", "wheel_RECORD_dosya_sayisi", "RecBole 1.2.1 wheel", rb["record"]["wheel_record_dosya"], "dosya", rel(RB),
        "record.wheel_record_dosya (= denetlenen; degismis [] / eksik [])", denetlenen=rb["record"]["denetlenen"], hash_eslesen=rb["record"]["denetlenen"] - len(rb["record"]["degismis"]))
    gt = rb["github_tag"]
    assert len(gt["dosyalar"]) == gt["dosya_sayisi"] and sum(bool(x["eslesti"]) for x in gt["dosyalar"]) == gt["bayt_bayt_esit"]
    rec("D.yazilim.github_karsilastirilan_dosya", "github_tag_ile_karsilastirilan_cekirdek_dosya", "RecBole 1.2.1 (tag 9a6f63d)", gt["dosya_sayisi"], "dosya", rel(RB),
        "github_tag.dosya_sayisi", commit=gt["commit"])
    rec("D.yazilim.github_bayt_esit", "github_tag_ile_bayt_bayt_esit_dosya", "RecBole 1.2.1 (tag 9a6f63d)", gt["bayt_bayt_esit"], "dosya", rel(RB),
        "github_tag.bayt_bayt_esit", farkli=[x["dosya"] for x in gt["dosyalar"] if not x["eslesti"]],
        bilinen_fark=[x.get("bilinen_fark") for x in gt["dosyalar"] if not x["eslesti"]], bilinen_fark_disinda_esit=gt["bilinen_fark_disinda_esit"])
    YM = DWS / "env" / "recbole" / "YAMALAR.md"; ym = YM.read_text(encoding="utf-8").splitlines()
    i = satir_bul(ym, "scipy_dok_uyum", "nnz 161616", "1.5e-8")
    mm = re.search(r"nnz (\d+), maks\. fark ([0-9.e\-]+)\)", ym[i]); assert mm
    rec("D.yazilim.scipy_yama.nnz", "normalize_komsuluk_sifir_olmayan_eleman", "LightGCN (SciPy uyum katmani)", int(mm.group(1)), "eleman", rel(YM), f"satir {i + 1}",
        aciklama="dok'suz kurulan matrisle ayni")
    rec("D.yazilim.scipy_yama.maxfark", "normalize_komsuluk_max_mutlak_fark", "LightGCN (SciPy uyum katmani)", float(mm.group(2)), "", rel(YM), f"satir {i + 1}")
    me = re.search(r"BPR s2020 epochs=(\d+)", ym[i]); assert me
    rec("D.yazilim.scipy_yama.bpr_tekrar_epoch", "katmanli_bpr_tekrar_kosumu_epoch", "BPR (SciPy uyum katmani etkin)", int(me.group(1)), "epoch", rel(YM), f"satir {i + 1}",
        aciklama="katmanli kosum K3 fg-onucus ile bit-bit ayni (metrics, per_user, preds md5)")

    # ortam (yontem.tex §Uygulama ayrıntıları): donanım ve sürüm sayıları
    KU = DWS / "env" / "KURULUM.md"; ku = KU.read_text(encoding="utf-8").splitlines()
    i = satir_bul(ku, "Donanım:", "i5-1035G1")
    mh = re.search(r"\((\d+) çekirdek / (\d+) iş parçacığı\), ([0-9]+),([0-9]+) GB RAM", ku[i]); assert mh
    for ad, v, b in [("cekirdek", int(mh.group(1)), "cekirdek"), ("is_parcacigi", int(mh.group(2)), "is parcacigi"), ("ram_gb", float(f"{mh.group(3)}.{mh.group(4)}"), "GB")]:
        rec(f"D.ortam.{ad}", f"donanim_{ad}", "Intel Core i5-1035G1", v, b, rel(KU), f"satir {i + 1} ('Donanım:')")
    cihaz = done(T1["bpr-varsayilan"][0])["metrics"]["cihaz"]
    mth = re.search(r"/ (\d+) thread", cihaz); assert mth
    rec("D.ortam.torch_thread", "torch_is_parcacigi", "PyTorch", int(mth.group(1)), "is parcacigi", rel(DWS / "runs" / T1["bpr-varsayilan"][0] / ".done"), "metrics.cihaz", cihaz=cihaz)
    RL = DWS / "env" / "requirements.lock"; rl = RL.read_text(encoding="utf-8").splitlines()
    for pk in ["hyperopt", "numpy", "pandas", "scipy", "torch"]:
        i = satir_bul(rl, f"{pk}=="); rec(f"D.ortam.surum.{pk}", f"paket_surumu_{pk}", pk, rl[i].split("==", 1)[1].strip(), "", rel(RL), f"satir {i + 1}")
    oy = json.loads((DWS / "env" / "ortam-yerel.json").read_text(encoding="utf-8"))
    rec("D.ortam.surum.python", "python_surumu", "Python", oy["python"], "", rel(DWS / "env" / "ortam-yerel.json"), "python")
    AP = DWS / "preregistration" / "search_protocol" / "arama_protokolu-v2.json"; ap = json.loads(AP.read_text(encoding="utf-8"))
    assert "0.2.5" in ap["arac"]
    rec("D.ortam.recbole_hyperopt_pini", "recbole_1.2.1_hyperopt_pini", "RecBole 1.2.1 (extra 'hyperopt')", "0.2.5", "", rel(AP), "arac",
        aciklama="RecBole 1.2.1 dist-info METADATA: Requires-Dist hyperopt (==0.2.5); extra == 'hyperopt'. Kurulu: D.ortam.surum.hyperopt")

    # ============================================================ (8) hipotez kartları: ön-kayıtlı aralık, tavan, karar (H.*)
    HD = DWS / "preregistration" / "hypotheses"
    num = lambda s_: float(s_.replace("−", "-").replace("+", ""))
    for k in range(1, 11):
        kart = f"H{k:02d}"; p_ = HD / f"{kart}.md"; L = p_.read_text(encoding="utf-8").splitlines()
        ib = satir_bul(L, "| Beklenen etki"); it = satir_bul(L, "| Literatürde görülmemiş"); ik = satir_bul(L, "- Karar:")
        mb = re.search(r"\*\*\[([−\-+0-9.]+), ([−\-+0-9.]+)\]\*\*", L[ib]); assert mb, kart
        mt = re.search(r"\*\*[^*]*?>\s*([+−\-]?[0-9.]+)\*\*", L[it]); assert mt, kart
        mk = re.search(r"\*\*(.+?)\*\*", L[ik]); assert mk, kart
        karar = mk.group(1).strip()
        kod = "TUT" if karar.upper().startswith("TUT") else ("ÖLDÜR" if karar.upper().startswith("ÖLDÜR") else None)
        assert kod, (kart, karar)
        rec(f"H.{kart}.beklenti", "on_kayitli_beklenen_aralik_dR@10", kart, [num(mb.group(1)), num(mb.group(2))], "", rel(p_),
            f"satir {ib + 1} ('Beklenen etki', ilk kalin aralik)", eksen="hipotez kartlari (hakem B4)")
        rec(f"H.{kart}.tavan", "literaturde_gorulmemis_esik_dR@10", kart, num(mt.group(1)), "", rel(p_), f"satir {it + 1} ('Literatürde görülmemiş kadar iyi eşiği', ilk kalin esik)",
            eksen="hipotez kartlari (hakem B4)")
        kbase = next(b_.split("|")[0] for b_, k_ in KART_ESLEME.items() if k_ == kart)
        olc = EV[f"{kbase}.recall@10.fark"]["deger"]; lo_, hi_ = num(mb.group(1)), num(mb.group(2))
        rec(f"H.{kart}.aralik_ici", "olculen_delta_on_kayitli_aralikta_mi", kart, bool(lo_ <= olc <= hi_), "", rel(p_) + ";evidence.json",
            f"satir {ib + 1} araligi vs {kbase}.recall@10.fark", olculen=olc, aralik=[lo_, hi_], tavan_asildi=bool(olc > num(mt.group(1))),
            kaynak_idler=[f"H.{kart}.beklenti", f"H.{kart}.tavan", f"{kbase}.recall@10.fark"], turetilmis="karsilastirma", eksen="hipotez kartlari (hakem B4)")
        rec(f"H.{kart}.karar", "kart_karari", kart, kod, "", rel(p_), f"satir {ik + 1} ('Karar:')", karar_metni=karar, eksen="hipotez kartlari (hakem B4)",
            uyari=("TUT ama kartin oncul mekanizmasi (n_layers 3 / reg_weight 1e-4) secilmedi; karsitlik iki degiskenli (hp + sabir 25), kazanc sabir adiminda "
                   "(A.beklenti.H10.aralik, SH.lightgcn.*)" if kart == "H10" else
                   ("TUT ama karsitlik iki degiskenli (hp + sabir 25); Delta_hp tek basina TUT esigini gecer (A.esl.bpr_ayarli_eksi_s25)" if kart == "H07" else None)))
    gl = (DWS / "gunluk" / "deney-gunlugu.md").read_text(encoding="utf-8").splitlines()
    i = satir_bul(gl, "sabır ablasyonu (ön-kayıtlı, kartsız")
    rec("H.sabir_kollari.kart", "hipotez_karti_var_mi", "sabir kollari (Tur 4a)", False, "", "DWS/gunluk/deney-gunlugu.md", f"satir {i + 1} ('ön-kayıtlı, kartsız')",
        mekanik_beklenti="DWS/kuyruk/tur4-sabir.beklenti.json (mutlak R@10 araliklari; P.beklenti.*)", eksen="hipotez kartlari (hakem B1/B4)",
        aciklama="sabir kollari kartsiz; yalniz mekanik beklenti dosyasi; sabir 25 karari H03 ihlali ve s2020/s2021 teshis egrilerinden sonra alindi")

    # ============================================================ (10) DG.* post-hoc teşhis: varsayılan hp, arama bölmesi (s2019) ve arama koşulları
    DGR = {"bpr": "20261011-171126_bpr-varsayilan-arama-s2019_s2019", "lightgcn": "20261011-171249_lightgcn-varsayilan-arama-s2019_s2019"}
    for mod, run in DGR.items():
        dn = done(run); assert int(dn["rc"]) == 0
        mt = dn["metrics"]; cf = json.loads((DWS / "runs" / run / "config.json").read_text(encoding="utf-8"))
        assert cf["kuyruk"] == "k5-teshis-s2019" and int(mt["seed"]) == 2019 and mt["konfig"] == "varsayilan.yaml"
        assert json.loads(mt["override"]) == {"valid_metric": "Recall@10", "stopping_step": 25, "epochs": 200}, run
        assert not any(k.startswith("test_") for k in mt), run
        arun, ej, _ = ARAMA[mod]
        spA = json.loads((DWS / "runs" / arun / "split_parmak_izi.json").read_text(encoding="utf-8"))["olculen"]
        spD = json.loads((DWS / "runs" / run / "split_parmak_izi.json").read_text(encoding="utf-8"))["olculen"]
        assert spA == spD, (mod, "arama bolmesiyle ayni degil")
        assert ej["sabit_override"].get("stopping_step") == 25 and ej["epoch_tavani"] == 200 and ej["sabit_override"].get("valid_metric") == "Recall@10", ej["sabit_override"]
        kw = dict(run_ids=[run], veri_seti="ml-100k (seed-2019 bolmesi)", eksen="post-hoc teshis (K5 sonrasi, hakem O5)", post_hoc=True, kanit_turu="post-hoc teshis",
                  aciklama="K5 test acilisindan SONRA eklenen, yalniz validation, arama bolmesinde tek kosum; on-kayitli degil")
        src = rel(DWS / "runs" / run / ".done")
        for m in ["valid_recall@10", "valid_ndcg@10", "best_epoch", "epoch_sayisi"]:
            rec(f"DG.{mod}_varsayilan_s2019.{m.replace('valid_', '')}", m, f"{MODEL_AD[mod + '-varsayilan']} (varsayilan hp, arama kosullari, s2019)", mt[m],
                "epoch" if "epoch" in m else "", src, f"metrics.{m}", seed=2019, **kw)
        sec = ej["s2019_valid_recall@10"]
        ici = round(sec - mt["valid_recall@10"], 6)
        hp5 = EV[f"A.esl.{mod}_ayarli_eksi_s25.recall@10.fark"]["deger"]
        rec(f"DG.{mod}.bolme_ici_hp_kazanci", "arama_bolmesi_ici_hp_kazanci_recall@10", f"arama-{mod}", ici, "", rel(DWS / "runs" / arun / "en_iyi.json") + ";" + src,
            f"en_iyi.json s2019_valid_recall@10 (secilen d{ej['en_iyi_deneme_no']:02d}) - DG.{mod}_varsayilan_s2019.recall@10", secilen_skor=sec,
            varsayilan_skor=mt["valid_recall@10"], kaynak_idler=[f"AR.{mod}.s2019_valid_recall@10", f"DG.{mod}_varsayilan_s2019.recall@10"], turetilmis="fark", seed=2019, **kw)
        rec(f"DG.{mod}.secim_iyimserligi", "secim_iyimserligi_recall@10", f"arama-{mod}", round(ici - hp5, 6), "", "evidence.json (turetilmis)",
            f"DG.{mod}.bolme_ici_hp_kazanci - A.esl.{mod}_ayarli_eksi_s25.recall@10.fark (5 bagimsiz tohum, Delta_hp)", bolme_ici=ici, bes_tohum_hp=hp5,
            kaynak_idler=[f"DG.{mod}.bolme_ici_hp_kazanci", f"A.esl.{mod}_ayarli_eksi_s25.recall@10.fark"], turetilmis="bolme ici kazanc - 5 tohum dogrulanmis kazanc",
            uyari="tek bolme (s2019), tek kosum: tahmin gurultuludur; 5 tohum ayarli kosumlari epochs 300, arama/teshis epochs 200 (LightGCN varsayilan best_epoch "
                  f"{mt['best_epoch']} < 200 -> tavan bu kosumu kesmedi)", **kw)

    # K6 (2026-10-13): Holm v2 (tur5_ekler.py) ana ailenin tam duyarlıklı ham p'lerini ve yardımcıları kullanır; kayıtlar değişmez
    return {"RP_EGRI": RP_EGRI, "P5": P5, "CMP": CMP, "ANA": ANA, "KART_ESLEME": KART_ESLEME,
            "holm": holm, "ga": ga, "tost": tost, "pt": pt, "satir_bul": satir_bul}


def te_istatistik(kayitlar, rec, seeds):
    """K5 test 40/40 tamamken (TEST_IZIN açıkken) çağrılır: test bölümünde ayarlı LightGCN − BPR için %95 GA ve TOST ±0.008."""
    K = {k["id"]: k for k in kayitlar}
    for km in ["recall@10", "ndcg@10"]:
        a = np.array([K[f"TE.lightgcn_ayarli.{km}.s{s}"]["deger"] for s in seeds], float)
        b = np.array([K[f"TE.bpr_ayarli.{km}.s{s}"]["deger"] for s in seeds], float)
        d = np.round(a - b, 6); n = len(d); se = d.std(ddof=1) / math.sqrt(n)
        t95 = float(stats.t.ppf(0.975, n - 1)); t90 = float(stats.t.ppf(0.95, n - 1))
        p_alt = float(1 - stats.t.cdf((d.mean() + ESIK_ESDEGER) / se, n - 1)); p_ust = float(stats.t.cdf((d.mean() - ESIK_ESDEGER) / se, n - 1))
        src = ";".join(K[f"TE.{m}.{km}.s{s}"]["kaynak_dosya"] for m in ("lightgcn_ayarli", "bpr_ayarli") for s in seeds)
        ids = [f"TE.{m}.{km}.s{s}" for m in ("lightgcn_ayarli", "bpr_ayarli") for s in seeds]
        rec(f"TE.ST.lightgcn_ayarli_eksi_bpr_ayarli.{km}.ga95", f"test_esl_fark_ga95_{km}", "LightGCN (ayarli) - BPR (ayarli)",
            [round(float(d.mean() - t95 * se), 6), round(float(d.mean() + t95 * se), 6)], "", src, f"metrics.test_{km}, ayni tohum, n={n}",
            ort=round(float(d.mean()), 6), se=round(float(se), 6), df=n - 1, kaynak_idler=ids, bolum="test", eksen="ayarli (K5 test)")
        rec(f"TE.ST.lightgcn_ayarli_eksi_bpr_ayarli.{km}.tost_0008", f"test_tost_p_{km}", "LightGCN (ayarli) - BPR (ayarli)", float(f"{max(p_alt, p_ust):.4g}"), "", src,
            f"metrics.test_{km}, esdegerlik siniri +-{ESIK_ESDEGER}", p_alt=float(f"{p_alt:.4g}"), p_ust=float(f"{p_ust:.4g}"),
            ga90=[round(float(d.mean() - t90 * se), 6), round(float(d.mean() + t90 * se), 6)], esdeger_005=bool(max(p_alt, p_ust) < 0.05), esik=ESIK_ESDEGER,
            kaynak_idler=ids, bolum="test", eksen="ayarli (K5 test)")
