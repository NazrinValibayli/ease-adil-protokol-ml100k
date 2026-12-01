# Beklenti Kapısı — kuyruk `tur5` aşama 2 → **GEÇTİ**
*2026-10-12 14:39* · metrik `valid_recall@10` (max) · beklenti: `tur5.beklenti.json` · 4 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| ease-ayarli | 2 | 0.2454 | 0.2398, 0.251 | 11.8 |
| bpr-ayarli | 2 | 0.2313 | 0.226, 0.2365 | 126.2 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | farkli_seedler_farkli | ease-ayarli: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | bpr-ayarli: seed'ler farklı |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟢 OK | min_kosum | 4 başarılı koşum (en az 4) |
| 🟢 OK | aralik | ease-ayarli: ort 0.2454 ∈ [0.1, 0.28] (ALT: Pop referansı − 2 std ≈ 0.10 (hata-analizi §0). ÜST: H11 'Mutlak valid R@10 > 0.28 → İNCELE') |
| 🟢 OK | aralik | bpr-ayarli: ort 0.2313 ∈ [0.1, 0.28] (ALT: Pop referansı − 2 std ≈ 0.10 (hata-analizi §0). ÜST: H11 'Mutlak valid R@10 > 0.28 → İNCELE') |
| 🟢 OK | aralik | bpr-ayarli: ort 0.2313 ∈ [0.2303, 0.2323] (Determinizm: bpr-ayarli s2020 0.2260 / s2021 0.2365 (tur3 20261010-100413/101534 = tur4 çapraz ref, bit-bit aynı), ortalama 0.23125 ± 0.001) |
| 🟢 OK | yon_vs | ease-ayarli vs bpr-ayarli: yönlü fark +0.01415, beklenen + (en az -0.015) |
| 🟢 OK | tavan | ease-ayarli vs bpr-ayarli: kazanç +0.01415 ≤ tavan 0.06  |
| 🟢 OK | sure_orani | ease-ayarli/bpr-ayarli süre oranı 0.09 ≤ 3.0 |
| 🟢 OK | ikincil_aralik | ease-ayarli/s2020 egitim_sure_sn=0.54 ∈ [0.01,1800] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 egitim_sure_sn=118.8 ∈ [0.01,1800] |
| 🟢 OK | ikincil_aralik | ease-ayarli/s2021 egitim_sure_sn=0.51 ∈ [0.01,1800] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 egitim_sure_sn=113 ∈ [0.01,1800] |
| 🟢 OK | ikincil_aralik | ease-ayarli/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | ease-ayarli/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | ease-ayarli/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | ease-ayarli/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | ease-ayarli/s2020 n_param=1 ∈ [1,168128] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 n_param=1.681e+05 ∈ [1,168128] |
| 🟢 OK | ikincil_aralik | ease-ayarli/s2021 n_param=1 ∈ [1,168128] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 n_param=1.681e+05 ∈ [1,168128] |
| 🟢 OK | ikincil_aralik | ease-ayarli/s2020 epoch_sayisi=1 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 epoch_sayisi=133 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | ease-ayarli/s2021 epoch_sayisi=1 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 epoch_sayisi=126 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | ease-ayarli/s2020 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | ease-ayarli/s2021 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | ease-ayarli/s2020 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | ease-ayarli/s2021 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 arama_seed=2019 ∈ [2019,2019] |
