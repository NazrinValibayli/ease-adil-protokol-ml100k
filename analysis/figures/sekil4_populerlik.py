# -*- coding: utf-8 -*-
"""Şekil 4 verisi — varsayılan eksen popülerlik kırılımı: head-%20 / kuyruk-%80 valid isabet oranı ve coverage@10.

Kaynak (gerçek çıktı): DWS/sonuclar/tur1-kirilim.csv (seed ort ± std) ve tur1-kirilim-seed.csv (seed başına);
ikisi de scripts/hata_analizi.py --cikti tur1 çıktısıdır (koşumlar: tahlil-tur1.md §0). Pop = analitik referans.
Çıktı: figures/data/sekil4_ozet.csv, figures/data/sekil4_seed.csv
"""
import csv, json, os
from pathlib import Path

MWS = Path(__file__).resolve().parents[2]
DWS = Path(os.environ.get("DWS", Path(__file__).resolve().parents[2]))
MODELLER = [("pop", "Pop", 0), ("bpr-varsayilan", "BPR", 1), ("itemknn-varsayilan", "ItemKNN", 2), ("neumf-varsayilan", "NeuMF", 3), ("lightgcn-varsayilan", "LightGCN", 4)]
OLCU = {"head": ("isabet_oge", "head20", "valid_isabet_orani"), "tail": ("isabet_oge", "kuyruk80", "valid_isabet_orani"),
        "cov": ("populerlik", "oneri", "coverage@10")}
oz = list(csv.DictReader(open(DWS / "results" / "tur1-kirilim.csv", encoding="utf-8")))
sd = list(csv.DictReader(open(DWS / "results" / "tur1-kirilim-seed.csv", encoding="utf-8")))
ev = {k["id"]: k for k in json.loads((MWS / "results" / "evidence.json").read_text(encoding="utf-8"))["kayitlar"]}
KISA = {"pop": "pop", "bpr-varsayilan": "bpr", "itemknn-varsayilan": "itemknn", "neumf-varsayilan": "neumf", "lightgcn-varsayilan": "lightgcn"}
dn = list(csv.DictReader(open(DWS / "results" / "tur1-dinamik.csv", encoding="utf-8")))  # best_epoch_metrics (erken plato işareti)
ozet, seed = [], []
for var, ad, x in MODELLER:
    row = {"model": ad, "x": x}
    for k, (b, g, m) in OLCU.items():
        r = [z for z in oz if z["bolum"] == b and z["grup"] == g and z["model"] == var and z["metrik"] == m]
        assert len(r) == 1
        row[k] = float(r[0]["ort"]); row[k + "_std"] = float(r[0]["std"])
        assert abs(ev[f"V.kir.{KISA[var]}.{b}.{g}.{m}"]["deger"] - row[k]) < 1e-6
    ozet.append(row)
    for s in [2020, 2021, 2022, 2023, 2024]:
        be = [z for z in dn if z["varyant"] == var and z["seed"] == str(s)]
        plato = int(var == "lightgcn-varsayilan" and int(be[0]["best_epoch_metrics"]) < 30) if be else 0
        srow = {"model": ad, "x": x, "xj": round(x + (s - 2022) * 0.09, 3), "seed": s, "plato": plato}
        for k, (b, g, m) in OLCU.items():
            r = [z for z in sd if z["bolum"] == b and z["grup"] == g and z["model"] == var and z["metrik"] == m and z["seed"] == str(s)]
            assert len(r) == 1
            srow[k] = float(r[0]["deger"])
        seed.append(srow)
out = MWS / "results" / "figure_data"; out.mkdir(parents=True, exist_ok=True)
for ad, rows in [("sekil4_ozet.csv", ozet), ("sekil4_seed.csv", seed)]:
    with open(out / ad, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(ozet)
