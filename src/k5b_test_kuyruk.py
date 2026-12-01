"""K5b TEST — İKİNCİ AÇILIŞ (H11/H12 kart ön-kaydı; orkestrasyon_durumu.md 2026-10-12).

Yalnız doğrulamada ön-kayıtlı kuralla seçilen kazanan (TUT alanlar içinde en büyük Δ) için test açılır:
H11 TUT (+0.0113), H12 ÖLDÜR (+0.0060 < 0.008) → kazanan = ease-ayarli. bpr-ayarli için ilk açılışın
(k5-test) koşumları yeniden kullanılır. Kuyruk satırları k5_test_kuyruk.py ile aynı kuralla üretilir.

Kullanım: PY scripts/k5b_test_kuyruk.py [--kuru]   → kuyruk/k5b-test.jsonl
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import k5_test_kuyruk as k5  # noqa: E402

KAZANAN = [("ease-ayarli", 10)]


def main():
    kos = k5.gecerli_kosumlar()
    satirlar = []
    for v, dk in KAZANAN:
        for s in k5.SEEDS:
            cf, m = kos[(v, s)]
            komut = list(cf["komut"])
            komut[komut.index("--run-dir") + 1] = "{RUN_DIR}"
            komut.append("--test-kilidi-ac")
            satirlar.append({
                "varyant": f"{v}-test", "seed": s,
                "etiket": f"K5b TEST İKİNCİ AÇILIŞ (yalnız doğrulama kazananı): {v} aynı komut + --test-kilidi-ac; ebeveyn valid R@10 {m['valid_recall@10']}",
                "hipotez": cf.get("hipotez") or "H11", "ebeveyn": cf["run_id"], "gpu_zorunlu": False, "asama": 3,
                "zaman_siniri_dk": float(dk),
                "kural": json.dumps({"nan_kes": True, "sabit_sn": 300, "ilerleme_zorunlu_sn": 600}),
                "komut": komut,
            })
    for r in satirlar:
        print(f"  {r['varyant']:22s} s{r['seed']}  eb={r['ebeveyn']}")
    if "--kuru" in sys.argv:
        return
    yol = os.path.join(k5.WS, "preregistration", "queues", "k5b-test.jsonl")
    if os.path.exists(yol):
        print("zaten var:", yol); sys.exit(3)
    with open(yol, "w", encoding="utf-8") as f:
        for r in satirlar:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"SONUÇ: {len(satirlar)} satır → {yol}")


if __name__ == "__main__":
    main()
