"""Şekil 2 v2 — iki eksen × altı model (EASE^R ve MultiVAE dahil), doğrulama Recall@10, tohum noktaları + ort±std.

Fark etiketi: her panelde rakip BPR'a (varsayılan / ayarlı) karşı eşleştirilmiş fark; ön-kayıtlı birincil Holm ailesindeki
(ST.aile.v2, 30 test) kıyaslarda p_Holm (p_H), aile dışında ham p (aynı tohum; t testi, df=4) — tohum değerleri DWS .done'dan okunur ve evidence.json'daki tohum kayıtlarıyla assert edilir.
Çıktı: figures/data/sekil2v2_{a,b}_{seed,ozet,ref}.csv, sekil2v2_eksen.csv (lx ve eksen yalnız yerleşimdir).
Kullanım: PY figures/scripts/sekil2_eksenler_v2.py
"""
import csv, json, math, os
from pathlib import Path

import numpy as np
from scipy import stats

MWS = Path(__file__).resolve().parents[2]
DWS = Path(os.environ.get("DWS", Path(__file__).resolve().parents[2]))
SEEDS = [2020, 2021, 2022, 2023, 2024]
# y sırası: üstte rakip BPR, altta EASE^R
MODELLER = [("bpr", "BPR", 6), ("itemknn", "ItemKNN", 5), ("neumf", "NeuMF", 4), ("lightgcn", "LightGCN", 3),
            ("multivae", "MultiVAE", 2), ("ease", "EASE$^{R}$", 1)]
PLATO_EPOCH = 30

ev = {k["id"]: k for k in json.loads((MWS / "results" / "evidence.json").read_text(encoding="utf-8"))["kayitlar"]}


def pfig(p, holm=False):
    a = "p_{\\mathrm{H}}" if holm else "p"
    if p < 0.001:
        return f"${a}<0.001$"
    return f"${a}={p:.3f}$" if p < 0.05 else f"${a}={p:.2f}$"  # Faz 5: p<0.05 üç hane (p_H 0.021 metinle aynı)


AILE = set(ev[ev["ST.aile.birincil"]["deger"]]["uyeler"])
KIYAS = {("varsayilan", "itemknn"): "EK.varsayilan.itemknn_eksi_bpr", ("varsayilan", "neumf"): "EK.varsayilan.neumf_eksi_bpr",
         ("varsayilan", "lightgcn"): "EK.varsayilan.lightgcn_eksi_bpr", ("varsayilan", "ease"): "V5.esl.ease_eksi_bpr",
         ("varsayilan", "multivae"): "V5.esl.multivae_eksi_bpr", ("ayarli", "ease"): "A5.esl.ease_ayarli_eksi_bpr_ayarli",
         ("ayarli", "multivae"): "A5.esl.multivae_ayarli_eksi_bpr_ayarli", ("ayarli", "itemknn"): "A5.esl.itemknn_ayarli_eksi_bpr_ayarli",
         ("ayarli", "neumf"): "A5.esl.neumf_ayarli_eksi_bpr_ayarli", ("ayarli", "lightgcn"): "A.esl.lightgcn_ayarli_eksi_bpr_ayarli"}


paneller = {}
for pan, eks, onek, ek in [("a", "varsayilan", "V", ""), ("b", "ayarli", "A", "_ayarli")]:
    vals_by = {}
    seed_rows, ozet_rows = [], []
    for m, ad, y in MODELLER:
        k = m + ek
        oz = ev[f"{onek}.{k}.recall@10.ort"]
        runs = oz["run_ids"]; assert len(runs) == 5, k
        vals = []
        for i, (s, run) in enumerate(zip(SEEDS, runs)):
            mt = json.loads((DWS / "runs" / run / ".done").read_text(encoding="utf-8"))["metrics"]
            assert int(mt["seed"]) == s, (k, s)
            v = mt["valid_recall@10"]; vals.append(v)
            assert v == ev[f"{onek}.{k}.recall@10.s{s}"]["deger"], (k, s)
            # Faz 5 (hakem-yeni-tur1 Ö6d): erken plato işareti varsayılan eksende LightGCN ve MultiVAE tohumlarına (best_epoch < 30)
            plato = int(eks == "varsayilan" and m in ("lightgcn", "multivae") and mt["best_epoch"] < PLATO_EPOCH)
            seed_rows.append({"model": ad, "y": round(y - 0.12 + (i - 2) * 0.07, 3), "seed": s, "recall": v,
                              "best_epoch": mt["best_epoch"], "plato": plato, "run": run})
        a = np.array(vals)
        assert abs(oz["deger"] - a.mean()) < 1e-6 and abs(oz["std"] - a.std(ddof=1)) < 1e-6, k
        vals_by[m] = a
        ozet_rows.append({"model": ad, "m": m, "y": y, "ort": round(float(a.mean()), 5), "std": round(float(a.std(ddof=1)), 5)})
    for r in ozet_rows:
        if r["m"] == "bpr":
            r["etiket"] = "rival (BPR)"
        else:
            d = vals_by[r["m"]] - vals_by["bpr"]
            p = stats.ttest_rel(vals_by[r["m"]], vals_by["bpr"]).pvalue
            # Faz 5 (hakem-yeni-tur1 Ö1/Ö11c): ön-kayıtlı birincil Holm ailesindeki (ST.aile.v2) kıyaslarda p_Holm, aile dışında ham p
            base = KIYAS[(eks, r["m"])]; u = f"{base}.recall@10"
            assert abs(ev[u + ".fark"]["deger"] - d.mean()) < 2e-6 and abs(ev[u + ".p_t"]["deger"] - p) <= 2e-3 * max(p, 1e-4), u
            if u in AILE:
                r["etiket"] = f"$\\Delta={d.mean():+.4f}$, {pfig(ev[f'ST.{u}.p_holm_v2']['deger'], holm=True)}"
            else:
                r["etiket"] = f"$\\Delta={d.mean():+.4f}$, {pfig(p)}"
                # TOST eşdeğerlik p'si etikete sığmıyor (Overfull); metinde verilir: ST.A.esl.lightgcn_ayarli_eksi_bpr_ayarli.recall@10.tost_0008
        del r["m"]
    paneller[pan] = (seed_rows, ozet_rows)

lo = min(min(r["recall"] for r in paneller[p][0]) for p in paneller)
lo = min(lo, min(r["ort"] - r["std"] for p in paneller for r in paneller[p][1]))
hi = max(max(r["recall"] for r in paneller[p][0]) for p in paneller)
hi = max(hi, max(r["ort"] + r["std"] for p in paneller for r in paneller[p][1]))
xmin, xmax = round(math.floor(lo / 0.01) * 0.01 - 0.005, 3), round(math.ceil(hi / 0.01) * 0.01 + 0.002, 3)

out = MWS / "results" / "figure_data"; out.mkdir(parents=True, exist_ok=True)
for pan, (seed_rows, ozet_rows) in paneller.items():
    for r in ozet_rows:
        r["lx"] = round(xmax + 0.001, 4)
    with open(out / f"sekil2v2_{pan}_seed.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(seed_rows[0])); w.writeheader(); w.writerows(seed_rows)
    with open(out / f"sekil2v2_{pan}_ozet.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(ozet_rows[0]), delimiter=";"); w.writeheader(); w.writerows(ozet_rows)
    rr = [r for r in ozet_rows if r["etiket"].startswith("rival")][0]
    with open(out / f"sekil2v2_{pan}_ref.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["x", "y"]); w.writerow([rr["ort"], 0.45]); w.writerow([rr["ort"], 6.55])
with open(out / "sekil2v2_eksen.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["xmin", "xmax"]); w.writerow([xmin, xmax])
print(f"ortak x araligi [{xmin}, {xmax}] (veri [{lo:.4f}, {hi:.4f}])")
for pan in paneller:
    for r in paneller[pan][1]:
        print(pan, r["model"], r["ort"], r["etiket"])
