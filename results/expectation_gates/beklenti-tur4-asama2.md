# Beklenti Kapısı — kuyruk `tur4` aşama 2 → **GEÇTİ**
*2026-10-11 13:47* · metrik `valid_recall@10` (max) · beklenti: `tur4.beklenti.json` · 4 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| lightgcn-ayarli | 2 | 0.2329 | 0.2301, 0.2356 | 755.0 |
| bpr-ayarli | 2 | 0.2313 | 0.226, 0.2365 | 81.8 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | farkli_seedler_farkli | lightgcn-ayarli: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | bpr-ayarli: seed'ler farklı |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟢 OK | min_kosum | 4 başarılı koşum (en az 4) |
| 🟢 OK | aralik | lightgcn-ayarli: ort 0.2329 ∈ [0.1, 0.28] (Pop referansı − 2 std ≈ 0.10 (hata-analizi §0); mutlak tavan 0.30 − 0.02 = 0.28 (türetilmiş)) |
| 🟢 OK | aralik | bpr-ayarli: ort 0.2313 ∈ [0.1, 0.28] (Pop referansı − 2 std ≈ 0.10 (hata-analizi §0); mutlak tavan 0.30 − 0.02 = 0.28 (türetilmiş)) |
| 🟢 OK | yon_vs | lightgcn-ayarli vs bpr-ayarli: yönlü fark +0.0016, beklenen + (en az -0.015) |
| 🟢 OK | tavan | lightgcn-ayarli vs bpr-ayarli: kazanç +0.0016 ≤ tavan 0.05  |
| 🟢 OK | sure_orani | lightgcn-ayarli/bpr-ayarli süre oranı 9.23 ≤ 60.0 |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli/s2020 egitim_sure_sn=847.9 ∈ [0.01,3600] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 egitim_sure_sn=73.33 ∈ [0.01,3600] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli/s2021 egitim_sure_sn=640.6 ∈ [0.01,3600] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 egitim_sure_sn=68.98 ∈ [0.01,3600] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli/s2020 n_param=1.681e+05 ∈ [168128,168128] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 n_param=1.681e+05 ∈ [168128,168128] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli/s2021 n_param=1.681e+05 ∈ [168128,168128] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 n_param=1.681e+05 ∈ [168128,168128] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli/s2020 epoch_sayisi=199 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 epoch_sayisi=133 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli/s2021 epoch_sayisi=154 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 epoch_sayisi=126 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli/s2020 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli/s2021 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli/s2020 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli/s2021 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 arama_seed=2019 ∈ [2019,2019] |
