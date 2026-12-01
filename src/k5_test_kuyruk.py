"""K5 TEST KUYRUĞU ÜRETECİ — test kilidi BİR KEZ açılır (dongu-pipeline.md K5 madde 2).

Her (varyant, seed) için en yeni geçerli (rc=0, metrics var, duman değil) koşumun komutu AYNEN
alınır, yalnız --run-dir yer tutucuya çevrilir ve --test-kilidi-ac eklenir. Varyant adı <v>-test,
ebeveyn = o koşum. Koşumlar deterministik olduğundan test koşumunun valid metrikleri ebeveyniyle
bit-bit aynı olmalıdır (k5_test_denetim.py denetler).

Kullanım: PY scripts/k5_test_kuyruk.py [--kuru]   → kuyruk/k5-test.jsonl
"""
import json, os, re, sys, glob

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEEDS = ["2020", "2021", "2022", "2023", "2024"]
# Ön-kayıt (şef, 2026-10-11, test'e bakılmadan): iki eksenin dört modeli. Sabır ara kolu (r10-s25) ve
# r10 kolları test'e girmez — mekanizma iddiaları validation'da kalır ve makalede böyle beyan edilir.
VARYANTLAR = [
    ("itemknn-varsayilan", 10), ("bpr-varsayilan", 15), ("neumf-varsayilan", 20), ("lightgcn-varsayilan", 40),
    ("itemknn-ayarli", 10), ("bpr-ayarli", 15), ("neumf-ayarli", 25), ("lightgcn-ayarli", 60),
]


def gecerli_kosumlar():
    out = {}
    for d in sorted(glob.glob(os.path.join(WS, "runs", "2026*"))):
        dn_p, cf_p = os.path.join(d, ".done"), os.path.join(d, "config.json")
        if not (os.path.exists(dn_p) and os.path.exists(cf_p)):
            continue
        dn = json.load(open(dn_p, encoding="utf-8"))
        m = dn.get("metrics") or {}
        if dn.get("rc") != 0 or "valid_recall@10" not in m or re.search(r'"epochs": 3[,}]', m.get("override") or ""):
            continue
        cf = json.load(open(cf_p, encoding="utf-8"))
        if "--test-kilidi-ac" in cf["komut"]:
            continue
        out[(cf["varyant"], str(cf["seed"]))] = (cf, m)  # sıralı → en yeni kazanır
    return out


def main():
    kuru = "--kuru" in sys.argv
    kos = gecerli_kosumlar()
    satirlar, eksik = [], []
    for v, dk in VARYANTLAR:
        for s in SEEDS:
            if (v, s) not in kos:
                eksik.append(f"{v} s{s}")
                continue
            cf, m = kos[(v, s)]
            komut = list(cf["komut"])
            i = komut.index("--run-dir")
            komut[i + 1] = "{RUN_DIR}"
            komut.append("--test-kilidi-ac")
            satirlar.append({
                "varyant": f"{v}-test", "seed": s,
                "etiket": f"K5 test (tek açılış): {v} aynı komut + --test-kilidi-ac; ebeveyn valid R@10 {m['valid_recall@10']}",
                "hipotez": cf.get("hipotez"), "ebeveyn": cf["run_id"], "gpu_zorunlu": False, "asama": 3,
                "zaman_siniri_dk": float(dk),
                "kural": json.dumps({"nan_kes": True, "sabit_sn": 300, "ilerleme_zorunlu_sn": 600}),
                "komut": komut,
            })
    if eksik:
        print("EKSİK ebeveyn:", ", ".join(eksik)); sys.exit(2)
    yol = os.path.join(WS, "preregistration", "queues", "k5-test.jsonl")
    for r in satirlar:
        print(f"  {r['varyant']:26s} s{r['seed']}  eb={r['ebeveyn']}")
    if kuru:
        print(f"(kuru) {len(satirlar)} satır"); return
    if os.path.exists(yol):
        print("kuyruk dosyası zaten var:", yol); sys.exit(3)
    with open(yol, "w", encoding="utf-8") as f:
        for r in satirlar:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"SONUÇ: {len(satirlar)} satır → {yol}")


if __name__ == "__main__":
    main()
