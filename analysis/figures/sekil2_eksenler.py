# -*- coding: utf-8 -*-
"""Şekil 2 (a+b) verisi — model başına 5 tohum doğrulama Recall@10 + ort ± std; (a) varsayılan eksen, (b) ayarlı eksen.

Kaynak (gerçek çıktı): DWS/runs/<run>/.done (metrics.valid_recall@10, best_epoch). Koşum listesi kanıt defterinden
(V.<m>.recall@10.ort / A.<m>_ayarli.recall@10.ort run_ids) alınır; her değer .done'dan okunur ve defterle eşitliği assert edilir.
Δ/p etiketleri: EK.<eksen>.<m>_eksi_<ref>.recall@10.{fark,p_t} (eksen içi en iyiye karşı eşleştirilmiş; build_evidence.py §i.6b).
Ortak x aralığı: iki panelin tüm tohum noktaları ve ort±std uçları kapsanır, 0.005'e dışa yuvarlanır (figure-plan: 2a aralığı taşarsa ortak aralık).
Çıktı: figures/data/sekil2_{a,b}_seed.csv, sekil2_{a,b}_ozet.csv, sekil2_{a,b}_ref.csv, sekil2_eksen.csv
       (lx sütunu ve sekil2_eksen.csv yalnız yerleşimdir, ölçüm değildir).
Çalıştırma: python -I -X utf8 figures/scripts/sekil2_eksenler.py
"""
import csv, json, math, os
from pathlib import Path
import numpy as np

MWS = Path(__file__).resolve().parents[2]
DWS = Path(os.environ.get("DWS", Path(__file__).resolve().parents[2]))
SEEDS = [2020, 2021, 2022, 2023, 2024]
MODELLER = [("bpr", "BPR", 4), ("itemknn", "ItemKNN", 3), ("neumf", "NeuMF", 2), ("lightgcn", "LightGCN", 1)]  # y sırası 2a ile aynı
PLATO_EPOCH = 30  # tahlil-tur1 §4 erken-plato tanımı: best_epoch < 30 (yalnız varsayılan eksen LightGCN için işaretlenir)
KISA_REF = {"bpr-varsayilan": "bpr", "itemknn-varsayilan": "itemknn", "neumf-varsayilan": "neumf", "lightgcn-varsayilan": "lightgcn",
            "bpr-ayarli": "bpr_ayarli", "itemknn-ayarli": "itemknn_ayarli", "neumf-ayarli": "neumf_ayarli", "lightgcn-ayarli": "lightgcn_ayarli"}

ev = {k["id"]: k for k in json.loads((MWS / "results" / "evidence.json").read_text(encoding="utf-8"))["kayitlar"]}


def pfig(p):
    if p is None:
        return "--"
    if p < 0.001:
        return "$p<0.001$"
    return f"$p={p:.3f}$" if p < 0.01 else f"$p={p:.2f}$"


paneller = {}
for pan, eks, onek, ek in [("a", "varsayilan", "V", ""), ("b", "ayarli", "A", "_ayarli")]:
    ref = KISA_REF[ev[f"EK.{eks}.recall@10.referans"]["deger"]]
    seed_rows, ozet_rows = [], []
    for m, ad, y in MODELLER:
        k = m + ek
        oz = ev[f"{onek}.{k}.recall@10.ort"]
        runs = oz["run_ids"]; assert len(runs) == 5
        vals = []
        for i, (s, run) in enumerate(zip(SEEDS, runs)):
            mt = json.loads((DWS / "runs" / run / ".done").read_text(encoding="utf-8"))["metrics"]
            assert int(mt["seed"]) == s
            v = mt["valid_recall@10"]; vals.append(v)
            assert v == ev[f"{onek}.{k}.recall@10.s{s}"]["deger"], (k, s)
            plato = int(eks == "varsayilan" and m == "lightgcn" and mt["best_epoch"] < PLATO_EPOCH)
            seed_rows.append({"model": ad, "y": round(y - 0.10 + (i - 2) * 0.07, 3), "seed": s, "recall": v, "best_epoch": mt["best_epoch"],
                              "plato": plato, "run": run})
        a = np.array(vals)
        assert abs(oz["deger"] - a.mean()) < 1e-6 and abs(oz["std"] - a.std(ddof=1)) < 1e-6
        if k == ref:
            lab = "reference (best mean)"
        else:
            f, p = ev[f"EK.{eks}.{k}_eksi_{ref}.recall@10.fark"], ev[f"EK.{eks}.{k}_eksi_{ref}.recall@10.p_t"]
            lab = f"$\\Delta={f['deger']:+.4f}$, {pfig(p['deger'])}"
        ozet_rows.append({"model": ad, "y": y, "ort": round(float(a.mean()), 5), "std": round(float(a.std(ddof=1)), 5), "etiket": lab})
    paneller[pan] = (seed_rows, ozet_rows, ref)

# ortak aralık
lo = min(min(r["recall"] for r in paneller[p][0]) for p in paneller)
lo = min(lo, min(r["ort"] - r["std"] for p in paneller for r in paneller[p][1]))
hi = max(max(r["recall"] for r in paneller[p][0]) for p in paneller)
hi = max(hi, max(r["ort"] + r["std"] for p in paneller for r in paneller[p][1]))
xmin, xmax = math.floor(lo / 0.005) * 0.005 - 0.005, math.ceil(hi / 0.005) * 0.005 + 0.002
xmin, xmax = round(xmin, 3), round(xmax, 3)

out = MWS / "results" / "figure_data"; out.mkdir(parents=True, exist_ok=True)
for pan, (seed_rows, ozet_rows, ref) in paneller.items():
    for r in ozet_rows:
        r["lx"] = round(xmax + 0.001, 4)
    with open(out / f"sekil2_{pan}_seed.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(seed_rows[0])); w.writeheader(); w.writerows(seed_rows)
    with open(out / f"sekil2_{pan}_ozet.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(ozet_rows[0]), delimiter=";"); w.writeheader(); w.writerows(ozet_rows)
    rr = [r for r, (_, _, y_) in zip(ozet_rows, MODELLER) if (r["model"] == next(ad for m, ad, _ in MODELLER if (m if pan == "a" else m + "_ayarli") == ref))][0]
    with open(out / f"sekil2_{pan}_ref.csv", "w", newline="", encoding="utf-8") as f:  # eksen referansı (en iyi ort.) düşey kesikli çizgi
        w = csv.writer(f); w.writerow(["x", "y"]); w.writerow([rr["ort"], 0.45]); w.writerow([rr["ort"], 4.55])
with open(out / "sekil2_eksen.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["xmin", "xmax"]); w.writerow([xmin, xmax])
print(f"ortak x araligi [{xmin}, {xmax}] (veri [{lo:.4f}, {hi:.4f}]); referans a={paneller['a'][2]} b={paneller['b'][2]}")
for pan in paneller:
    for r in paneller[pan][1]:
        print(pan, r["model"], r["ort"], r["std"], r["etiket"])
