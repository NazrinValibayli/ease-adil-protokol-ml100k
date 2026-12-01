# -*- coding: utf-8 -*-
"""Şekil 5 verisi — sabır duyarlılığı: RecBole erken durdurma kuralının s25 eğrilerinde p = 1..25 için yeniden oynatılması.

Kaynak (gerçek çıktı): DWS/runs/<model>-varsayilan-r10-s25 koşumlarının progress.jsonl dosyaları (5 tohum × BPR/NeuMF/LightGCN;
koşum listesi defterden: P.<m>_s25.recall@10.ort run_ids). Kural: build_evidence.py::recbole_oynat (RecBole 1.2.1 early_stopping birebir).
Her değer defterdeki RP.<m>_s25egri.secim_{recall,mrr}.sabirNN kaydıyla assert edilir (veri gömülmez, defterle aynı hesap).
MRR@10 seçiminde oynatmanın eğri içinde durmadığı (sansürlü) sabırlar 'nan' yazılır ve çizilmez.
Çıktı: figures/data/sekil5_recall.csv, sekil5_mrr.csv, sekil5_isaret.csv
"""
import csv, json, math, os
from pathlib import Path

MWS = Path(__file__).resolve().parents[2]
DWS = Path(os.environ.get("DWS", Path(__file__).resolve().parents[2]))
ev = {k["id"]: k for k in json.loads((MWS / "results" / "evidence.json").read_text(encoding="utf-8"))["kayitlar"]}
out = MWS / "results" / "figure_data"; out.mkdir(parents=True, exist_ok=True)
MOD = ["bpr", "neumf", "lightgcn"]


def oynat(P, k, s):  # RecBole 1.2.1 utils.early_stopping: >= ile güncelle, sayaç > sabır -> dur
    best, cur, sec = -math.inf, 0, None
    for i, row in enumerate(P):
        if row[k] >= best:
            best, cur, sec = row[k], 0, i
        else:
            cur += 1
            if cur > s:
                return sec, i
    return sec, None


def ort_sd(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1))


egri = {m: [[json.loads(l) for l in (DWS / "runs" / r / "progress.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
            for r in ev[f"P.{m}_s25.recall@10.ort"]["run_ids"]] for m in MOD}
for ad, anahtar in [("recall", "valid_recall@10"), ("mrr", "valid_mrr@10")]:
    with open(out / f"sekil5_{ad}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["p"] + [c for m in MOD for c in (m, m + "_sd")])
        for p in range(1, 26):
            row = [p]
            for m in MOD:
                sel = [oynat(P, anahtar, p) for P in egri[m]]
                k = ev[f"RP.{m}_s25egri.secim_{ad}.sabir{p:02d}"]
                if any(st is None for _, st in sel):  # sansürlü: seçim bilinmiyor
                    assert k["deger"] is None
                    row += ["nan", "nan"]
                    continue
                mu, sd = ort_sd([P[s]["valid_recall@10"] for P, (s, _) in zip(egri[m], sel)])
                assert abs(mu - k["deger"]) < 1e-6 and abs(sd - k["std"]) < 1e-6, (m, ad, p)
                row += [f"{mu:.6f}", f"{sd:.6f}"]
            w.writerow(row)
# işaret: p=10 (RecBole varsayılanı) ve p=25 (protokol v2) — defter kayıtlarından
with open(out / "sekil5_isaret.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["p", "etiket"])
    w.writerow([10, "RecBole default"]); w.writerow([25, "protocol v2"])
print({m: (ev[f"RP.{m}_s25egri.secim_recall.sabir10"]["deger"], ev[f"RP.{m}_s25egri.secim_recall.sabir25"]["deger"]) for m in MOD})
