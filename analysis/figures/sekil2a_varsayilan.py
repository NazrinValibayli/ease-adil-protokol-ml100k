# -*- coding: utf-8 -*-
"""Şekil 2a verisi — varsayılan eksen, model başına 5 seed valid Recall@10 + ort ± std.

Kaynak (gerçek çıktı): DWS/runs/<run>/.done (metrics.valid_recall@10, best_epoch) ve
DWS/sonuclar/tur1-eslesmis.csv (BPR'a karşı seed-düzeyi eşleştirilmiş fark + p_t).
Koşum seçimi hata_analizi.py::gecerli_kosum kuralıyla aynı (rc=0, en son, id <= 20261010-074000).
Çıktı: figures/data/sekil2a_seed.csv, figures/data/sekil2a_ozet.csv
Çalıştırma: python -I -X utf8 figures/scripts/sekil2a_varsayilan.py
"""
import csv, glob, json, os
from pathlib import Path
import numpy as np

MWS = Path(__file__).resolve().parents[2]
DWS = Path(os.environ.get("DWS", Path(__file__).resolve().parents[2]))
SEEDS = [2020, 2021, 2022, 2023, 2024]
KESIM = "20261010-074000"
# y konumu: üstte BPR (referans). Etiketler İngilizce (figure-style kural 3).
MODELLER = [("bpr-varsayilan", "BPR", 4), ("itemknn-varsayilan", "ItemKNN", 3), ("neumf-varsayilan", "NeuMF", 2), ("lightgcn-varsayilan", "LightGCN", 1)]
PLATO_EPOCH = 30  # tahlil-tur1 §4 erken-plato tanımı: best_epoch < 30


def secilen(var, seed):
    sec = None
    for a in sorted(glob.glob(str(DWS / "runs" / f"*_{var}_s{seed}"))):
        d = Path(a)
        if d.name[:15] > KESIM or not (d / ".done").exists():
            continue
        if int(json.loads((d / ".done").read_text(encoding="utf-8"))["rc"]) == 0 and (d / "metrics.json").exists():
            sec = d
    return sec


ev = {k["id"]: k for k in json.loads((MWS / "results" / "evidence.json").read_text(encoding="utf-8"))["kayitlar"]}
KISA = {"bpr-varsayilan": "bpr", "itemknn-varsayilan": "itemknn", "neumf-varsayilan": "neumf", "lightgcn-varsayilan": "lightgcn"}
esl = list(csv.DictReader(open(DWS / "results" / "tur1-eslesmis.csv", encoding="utf-8")))

seed_rows, ozet_rows = [], []
for var, ad, y in MODELLER:
    vals = []
    for i, s in enumerate(SEEDS):
        d = secilen(var, s)
        m = json.loads((d / ".done").read_text(encoding="utf-8"))["metrics"]
        v = m["valid_recall@10"]; vals.append(v)
        assert v == ev[f"V.{KISA[var]}.recall@10.s{s}"]["deger"]
        plato = int(var == "lightgcn-varsayilan" and m["best_epoch"] < PLATO_EPOCH)
        # seedler satirin alt bandinda (y-0.24..y+0.04); ort+-std ust bantta (y+0.22)
        seed_rows.append({"model": ad, "y": round(y - 0.10 + (i - 2) * 0.07, 3), "seed": s, "recall": v, "best_epoch": m["best_epoch"], "plato": plato,
                          "run": d.name})
    a = np.array(vals)
    if var == "bpr-varsayilan":
        lab = "reference"
    else:
        r = [x for x in esl if x["karsilastirma"] == f"{var} - bpr-varsayilan" and x["seed"] == "seed-duzeyi" and x["metrik"] == "recall@10"][0]
        lab = f"$\\Delta={float(r['ort_fark']):+.4f}$, $p={float(r['p_t']):.2f}$"
    ozet_rows.append({"model": ad, "y": y, "ort": round(float(a.mean()), 5), "std": round(float(a.std(ddof=1)), 5), "etiket": lab})
    e = ev[f"V.{KISA[var]}.recall@10.ort"]
    assert abs(e["deger"] - a.mean()) < 1e-6 and abs(e["std"] - a.std(ddof=1)) < 1e-6

out = MWS / "results" / "figure_data"; out.mkdir(parents=True, exist_ok=True)
with open(out / "sekil2a_seed.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(seed_rows[0])); w.writeheader(); w.writerows(seed_rows)
with open(out / "sekil2a_ozet.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(ozet_rows[0]), delimiter=";"); w.writeheader(); w.writerows(ozet_rows)
bpr = [r for r in ozet_rows if r["model"] == "BPR"][0]
with open(out / "sekil2a_bprref.csv", "w", newline="", encoding="utf-8") as f:  # BPR ort. düşey referans çizgisi
    w = csv.writer(f); w.writerow(["x", "y"]); w.writerow([bpr["ort"], 0.45]); w.writerow([bpr["ort"], 4.55])
print("yazildi:", out / "sekil2a_seed.csv", out / "sekil2a_ozet.csv")
