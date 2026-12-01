# Beklenti Kapısı — kuyruk `k3-baseline` aşama 3 → **İHLAL — BÜYÜK KOŞUMA GEÇİLMEZ**
*2026-10-10 00:07* · metrik `valid_recall@10` (max) · beklenti: `k3-baseline.beklenti.json` · 10 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| baseline | 3 | 0.2096 | 0.2092, 0.2156, 0.2041 | 51.4 |
| bpr-varsayilan | 5 | 0.2119 | 0.2085, 0.2187, 0.1987, 0.2215, 0.2119 | 50.1 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🔴 İHLAL | mekanik | 2 koşum rc≠0: 20261009-235910_baseline_s2022(rc=1), 20261009-235943_baseline_s2023(rc=1) |
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | farkli_seedler_farkli | baseline: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | bpr-varsayilan: seed'ler farklı |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟡 UYARI | min_kosum | 8 başarılı koşum (en az 10) |
| 🟢 OK | aralik | baseline: ort 0.2096 ∈ [0.2019, 0.2345] (RecBole quick-start BPR ml-100k best-valid Recall@10 0.2195 (docs v1.2.1 general.rst @9a6f63d, test.yaml) ve 0.2169 (README v1.2.1) ± tolerans 0.015 (iki resmî koşum arası test farkı 0.0155; notlar/literatur-cipa.md §3 Seçenek A) — replikasyon kapısının YEŞİL aralığı) |
| 🟢 OK | aralik | bpr-varsayilan: ort 0.2119 ∈ [0.1869, 0.2495] (Literatürde saf-varsayılan konfig (batch 2048, epochs 300, load_col rating+timestamp) için valid değeri YOK; test.yaml'dan farkı yalnız train_batch_size/epochs/load_col (literatur-cipa.md §2.1 KRİTİK FARK) → çıpa 0.2169–0.2195 ± 2×tolerans (SARI bandı, §3). Dışına çıkış: varsayılan eksenin BPR kolu replikasyon kolundan beklenmedik ölçüde ayrışıyor → teşhis.) |
| 🟢 OK | sure_orani | bpr-varsayilan/baseline süre oranı 0.97 ≤ 3.0 |
| 🟢 OK | ikincil_aralik | baseline/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline/s2024 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2022 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2023 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2024 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline/s2024 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2022 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2023 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2024 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline/s2020 n_param=1.681e+05 ∈ [168128,168128] |
| 🟢 OK | ikincil_aralik | baseline/s2021 n_param=1.681e+05 ∈ [168128,168128] |
| 🟢 OK | ikincil_aralik | baseline/s2024 n_param=1.681e+05 ∈ [168128,168128] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2020 n_param=1.681e+05 ∈ [168128,168128] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2021 n_param=1.681e+05 ∈ [168128,168128] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2022 n_param=1.681e+05 ∈ [168128,168128] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2023 n_param=1.681e+05 ∈ [168128,168128] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2024 n_param=1.681e+05 ∈ [168128,168128] |
| 🟢 OK | ikincil_aralik | baseline/s2020 egitim_sure_sn=43.31 ∈ [1,1800] |
| 🟢 OK | ikincil_aralik | baseline/s2021 egitim_sure_sn=46.59 ∈ [1,1800] |
| 🟢 OK | ikincil_aralik | baseline/s2024 egitim_sure_sn=32.79 ∈ [1,1800] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2020 egitim_sure_sn=36.53 ∈ [1,1800] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2021 egitim_sure_sn=43.22 ∈ [1,1800] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2022 egitim_sure_sn=23.18 ∈ [1,1800] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2023 egitim_sure_sn=58.11 ∈ [1,1800] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2024 egitim_sure_sn=40.17 ∈ [1,1800] |

## Yapılacak
1. Koşum kuyruğu durdu; sıradaki aşama başlatılmadı.
2. Her İHLAL için hata hipotezi kur (beklenti-ihlali.md): kurulum/veri yolu/seed/metrik hesabı.
3. Düzeltme sonra duman aşamasından yeniden; aynı kuyruk adı tekrar koşulmaz (`<ad>-v2`).
4. Beklenti yanlışsa: kaynağıyla düzelt (eşiği sonucu geçirmek için gevşetme yasak).
