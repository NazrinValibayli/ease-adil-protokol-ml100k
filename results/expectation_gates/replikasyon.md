# Replikasyon Kapısı — YEŞİL
*2026-10-10 00:07* · metrik `valid_recall@10` (yüksek iyi)

| | değer |
|---|---|
| Literatür değeri/aralığı | 0.2169 – 0.2195 |
| Kaynak | RecBole quick-start BPR ml-100k best-valid Recall@10: 0.2195 (docs v1.2.1, general.rst @9a6f63d) ve 0.2169 (README v1.2.1, RecBole 0.x logu); RS 8:1:1, full, seed 2020 |
| Tolerans (mutlak) | ±0.015 → kabul aralığı [0.2019, 0.2345] |
| Bizim baseline (baseline) | **0.2095 ± 0.00744** (n=5 seed: 2020, 2021, 2022, 2023, 2024) |
| Seed değerleri | 0.2092, 0.2156, 0.2005, 0.2181, 0.2041 |

**Karar:** YEŞİL — Baseline literatür aralığını tolerans içinde tekrarlıyor. Manipülasyon fazı açılabilir.

Bu tablo makalenin Deneysel Kurulum bölümüne "baseline replikasyonu" olarak girer
(literatür değeri `kaynak: literatur` etiketiyle evidence.json'a alınır).
