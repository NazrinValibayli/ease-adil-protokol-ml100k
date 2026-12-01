# Beklenti Kapısı — kuyruk `tur5-mv` aşama 2 → **GEÇTİ**
*2026-10-13 00:10* · metrik `valid_recall@10` (max) · beklenti: `tur5-mv.beklenti.json` · 4 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| multivae-ayarli | 2 | 0.2372 | 0.2355, 0.2389 | 178.8 |
| bpr-ayarli | 2 | 0.2313 | 0.226, 0.2365 | 81.7 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | farkli_seedler_farkli | multivae-ayarli: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | bpr-ayarli: seed'ler farklı |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟢 OK | min_kosum | 4 başarılı koşum (en az 4) |
| 🟢 OK | aralik | multivae-ayarli: ort 0.2372 ∈ [0.1, 0.28] (ALT: Pop referansı − 2 std ≈ 0.10 (hata-analizi §0). ÜST: H12 'Mutlak valid R@10 > 0.28 → İNCELE') |
| 🟢 OK | aralik | bpr-ayarli: ort 0.2313 ∈ [0.1, 0.28] (ALT: Pop referansı − 2 std ≈ 0.10 (hata-analizi §0). ÜST: H12 'Mutlak valid R@10 > 0.28 → İNCELE') |
| 🟢 OK | aralik | bpr-ayarli: ort 0.2313 ∈ [0.2303, 0.2323] (Determinizm: bpr-ayarli s2020 0.2260 / s2021 0.2365 (tur3 = tur4 bit-bit), ortalama 0.23125 ± 0.001) |
| 🟢 OK | yon_vs | multivae-ayarli vs bpr-ayarli: yönlü fark +0.00595, beklenen + (en az -0.025) |
| 🟢 OK | tavan | multivae-ayarli vs bpr-ayarli: kazanç +0.00595 ≤ tavan 0.045  |
| 🟢 OK | sure_orani | multivae-ayarli/bpr-ayarli süre oranı 2.19 ≤ 15.0 |
| 🟢 OK | ikincil_aralik | multivae-ayarli/s2020 egitim_sure_sn=168.4 ∈ [0.01,1800] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 egitim_sure_sn=73.01 ∈ [0.01,1800] |
| 🟢 OK | ikincil_aralik | multivae-ayarli/s2021 egitim_sure_sn=166.4 ∈ [0.01,1800] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 egitim_sure_sn=69.27 ∈ [0.01,1800] |
| 🟢 OK | ikincil_aralik | multivae-ayarli/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | multivae-ayarli/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | multivae-ayarli/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | multivae-ayarli/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | multivae-ayarli/s2020 n_param=2.138e+06 ∈ [168128,2301411] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 n_param=1.681e+05 ∈ [168128,2301411] |
| 🟢 OK | ikincil_aralik | multivae-ayarli/s2021 n_param=2.138e+06 ∈ [168128,2301411] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 n_param=1.681e+05 ∈ [168128,2301411] |
| 🟢 OK | ikincil_aralik | multivae-ayarli/s2020 epoch_sayisi=192 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 epoch_sayisi=133 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | multivae-ayarli/s2021 epoch_sayisi=191 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 epoch_sayisi=126 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | multivae-ayarli/s2020 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | multivae-ayarli/s2021 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | multivae-ayarli/s2020 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | multivae-ayarli/s2021 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 arama_seed=2019 ∈ [2019,2019] |
