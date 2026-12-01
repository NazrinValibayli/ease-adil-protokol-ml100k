#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""tur4-sabir kuyruğu: ayarlı eksen protokol v2'nin tek protokol değişikliği (stopping_step 10→25)
etkisini aramadan ayıran kollar. Ebeveyn = aynı seed'in <model>-varsayilan-r10 koşumu (tur2, rc=0, en yeni).
Beklenti: kuyruk/tur4-sabir.beklenti.json (koşumdan önce yazıldı). Kuyruğu BAŞLATMAZ."""
import json
import os
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
WS = Path(__file__).resolve().parents[1]
SK = WS / "src" / "runner"
PY = os.environ.get("PYTHON", sys.executable).replace("\\", "/")
RAKIP = (WS / "src" / "rakip_kos.py").as_posix()
MODEL = {"bpr": "BPR", "lightgcn": "LightGCN", "neumf": "NeuMF"}
ZAMAN = {"bpr": 30.0, "lightgcn": 50.0, "neumf": 35.0}
K_KISA = {"nan_kes": True, "sabit_sn": 120, "ilerleme_zorunlu_sn": 300}
K_TAM = {"nan_kes": True, "min_adim": 30, "alt_sinir": {"valid_recall@10": 0.05}, "sabit_sn": 120,
         "ilerleme_zorunlu_sn": 300}


def ebeveyn(varyant, seed):
    aday = []
    for d in (WS / "runs").iterdir():
        c, f = d / "config.json", d / ".done"
        if c.exists() and f.exists():
            cj = json.loads(c.read_text(encoding="utf-8"))
            dj = json.loads(f.read_text(encoding="utf-8"))
            if cj.get("varyant") == varyant and str(cj.get("seed")) == str(seed) and dj.get("rc") == 0:
                aday.append(d.name)
    return max(aday) if aday else None


def ekle(asama, varyant, seed, eb, sets, zaman, kural, etiket):
    k = [PY, str(SK / "kuyruk.py"), "--kok", str(WS), "ekle", "tur4-sabir", "--asama", str(asama),
         "--varyant", varyant, "--seed", str(seed), "--ebeveyn", eb, "--etiket", etiket,
         "--zaman-siniri-dk", str(zaman), "--kural", json.dumps(kural), "--",
         PY, RAKIP, "--model", MODEL[varyant.split("-")[0]], "--config", "varsayilan.yaml",
         "--seed", str(seed), "--run-dir", "{RUN_DIR}"]
    for s in sets:
        k += ["--set", s]
    subprocess.run(k, check=True)


def main():
    eksik = [(m, s) for m in MODEL for s in range(2020, 2025) if not ebeveyn(f"{m}-varsayilan-r10", s)]
    if eksik:
        print("EKSİK ebeveyn:", eksik)
        return 2
    sets = ["valid_metric=Recall@10", "stopping_step=25"]
    for m in MODEL:
        ekle(1, f"{m}-varsayilan-r10-s25-kisa", 2020, ebeveyn(f"{m}-varsayilan-r10", 2020), sets + ["epochs=3"],
             5.0, K_KISA, f"duman sabır: {MODEL[m]} r10 + stopping_step=25, epochs=3")
    for s in range(2020, 2025):
        for m in MODEL:
            ekle(3, f"{m}-varsayilan-r10-s25", s, ebeveyn(f"{m}-varsayilan-r10", s), sets, ZAMAN[m], K_TAM,
                 f"sabır ablasyonu: {MODEL[m]} varsayilan + valid_metric=Recall@10, stopping_step 10->25 (tek degisken)")
    print("tur4-sabir: 18 satır yazıldı")
    return 0


if __name__ == "__main__":
    sys.exit(main())
