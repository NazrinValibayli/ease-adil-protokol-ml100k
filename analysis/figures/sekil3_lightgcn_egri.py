# -*- coding: utf-8 -*-
"""Şekil 3 verisi — LightGCN valid Recall@10 epoch eğrisi (teşhis koşumları, sabır 300; DAMGASIZ, leaderboard dışı).

Kaynak (gerçek çıktı): DWS/runs/20261010-010843_lightgcn-teshis-uzun_s{2020,2021}/progress.jsonl;
varsayılan durdurma noktası = aynı seed'in varsayılan koşumunun metrics.json best_epoch / epoch_sayisi
(DWS/runs/<lightgcn-varsayilan>/.done) — yörünge özdeşliği evidence T.lightgcn.s*.yorunge_ozdeslik_maxfark;
BPR-varsayılan seviyesi = DWS/runs/<bpr-varsayilan>/.done metrics.valid_recall@10 (aynı seed = aynı split).
Çıktı: figures/data/sekil3_egri_s2020.csv, sekil3_egri_s2021.csv, sekil3_isaret.csv
"""
import csv, json, os
from pathlib import Path

MWS = Path(__file__).resolve().parents[2]
DWS = Path(os.environ.get("DWS", Path(__file__).resolve().parents[2]))
TESHIS = {2020: "20261010-010843_lightgcn-teshis-uzun_s2020", 2021: "20261010-010843_lightgcn-teshis-uzun_s2021"}
VARS_LGCN = {2020: "20261010-041805_lightgcn-varsayilan_s2020", 2021: "20261010-042253_lightgcn-varsayilan_s2021"}
VARS_BPR = {2020: "20261010-041437_bpr-varsayilan_s2020", 2021: "20261010-042012_bpr-varsayilan_s2021"}
ev = {k["id"]: k for k in json.loads((MWS / "results" / "evidence.json").read_text(encoding="utf-8"))["kayitlar"]}
out = MWS / "results" / "figure_data"; out.mkdir(parents=True, exist_ok=True)
isaret = []
for s, run in TESHIS.items():
    assert not (DWS / "runs" / run / ".done").exists()  # damgasız teşhis koşumu
    P = [json.loads(l) for l in (DWS / "runs" / run / "progress.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    with open(out / f"sekil3_egri_s{s}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["epoch", "recall", "mrr"])
        for r in P:
            w.writerow([r["epoch"], r["valid_recall@10"], r["valid_mrr@10"]])
    m = json.loads((DWS / "runs" / VARS_LGCN[s] / ".done").read_text(encoding="utf-8"))["metrics"]
    b = json.loads((DWS / "runs" / VARS_BPR[s] / ".done").read_text(encoding="utf-8"))["metrics"]
    sec = P[m["best_epoch"]]; assert sec["epoch"] == m["best_epoch"]
    assert abs(sec["valid_recall@10"] - m["valid_recall@10"]) < 1e-9  # teşhis yörüngesi = varsayılan koşum (durmaya kadar)
    tepe = max(P, key=lambda r: r["valid_recall@10"])
    assert tepe["valid_recall@10"] == ev[f"T.lightgcn.s{s}.recall@10.tepe"]["deger"]
    isaret.append({"seed": s, "sec_epoch": m["best_epoch"], "sec_recall": m["valid_recall@10"], "durma_epoch": m["epoch_sayisi"] - 1,
                   "bpr_recall": b["valid_recall@10"], "tepe_epoch": tepe["epoch"], "tepe_recall": tepe["valid_recall@10"], "son_epoch": P[-1]["epoch"],
                   "etiket": f"seed {s}: default selection at epoch {m['best_epoch']}",
                   # YERLEŞİM (ölçüm değil): etiketin konduğu boş bölge, veri koordinatında; öncü çizgi işaretçiden buraya
                   "lx": 30 if s == 2020 else 118, "ly": 0.142 if s == 2020 else 0.234, "anker": "west" if s == 2020 else "east"})
    with open(out / f"sekil3_bpr_s{s}.csv", "w", newline="", encoding="utf-8") as f:  # BPR-varsayılan yatay seviye (aynı seed)
        w = csv.writer(f); w.writerow(["epoch", "recall"]); w.writerow([0, b["valid_recall@10"]]); w.writerow([P[-1]["epoch"], b["valid_recall@10"]])
with open(out / "sekil3_isaret.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(isaret[0]), delimiter=";"); w.writeheader(); w.writerows(isaret)
with open(out / "sekil3_oncu.csv", "w", newline="", encoding="utf-8") as f:  # öncü çizgiler: işaretçi -> etiket (boş satır = kopuk)
    f.write("x,y\n")
    for r in isaret:
        f.write(f"{r['sec_epoch']},{r['sec_recall']}\n{r['lx']},{r['ly']}\n\n")
print(isaret)
