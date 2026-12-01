# Beklenti Kapısı — kuyruk `tur5-mv-varsayilan` aşama 2 → **GEÇTİ**
*2026-10-12 14:54* · metrik `valid_recall@10` (max) · beklenti: `tur5-mv-varsayilan.beklenti.json` · 4 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| multivae-varsayilan | 2 | 0.2257 | 0.2276, 0.2237 | 161.4 |
| bpr-varsayilan | 2 | 0.2136 | 0.2085, 0.2187 | 67.7 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | farkli_seedler_farkli | multivae-varsayilan: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | bpr-varsayilan: seed'ler farklı |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟢 OK | min_kosum | 4 başarılı koşum (en az 4) |
| 🟢 OK | aralik | multivae-varsayilan: ort 0.2257 ∈ [0.1, 0.28] (ALT: Pop referansı valid R@10 0.1153 − 2 std ≈ 0.10 (hata-analizi §0). ÜST: H12 'Mutlak valid R@10 > 0.28 → İNCELE') |
| 🟢 OK | aralik | bpr-varsayilan: ort 0.2136 ∈ [0.1, 0.28] (ALT: Pop referansı valid R@10 0.1153 − 2 std ≈ 0.10 (hata-analizi §0). ÜST: H12 'Mutlak valid R@10 > 0.28 → İNCELE') |
| 🟢 OK | aralik | bpr-varsayilan: ort 0.2136 ∈ [0.2126, 0.2146] (Determinizm: bpr-varsayilan s2020 0.2085 / s2021 0.2187, ortalama 0.2136 ± 0.001) |
| 🟢 OK | yon_vs | multivae-varsayilan vs bpr-varsayilan: yönlü fark +0.01205, beklenen + (en az -0.04) |
| 🟢 OK | tavan | multivae-varsayilan vs bpr-varsayilan: kazanç +0.01205 ≤ tavan 0.045  |
| 🟢 OK | sure_orani | multivae-varsayilan/bpr-varsayilan süre oranı 2.39 ≤ 20.0 |
| 🟢 OK | ikincil_aralik | multivae-varsayilan/s2020 egitim_sure_sn=175 ∈ [0.01,1800] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2020 egitim_sure_sn=52.69 ∈ [0.01,1800] |
| 🟢 OK | ikincil_aralik | multivae-varsayilan/s2021 egitim_sure_sn=123.2 ∈ [0.01,1800] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2021 egitim_sure_sn=61.96 ∈ [0.01,1800] |
| 🟢 OK | ikincil_aralik | multivae-varsayilan/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | multivae-varsayilan/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | multivae-varsayilan/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | multivae-varsayilan/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | multivae-varsayilan/s2020 n_param=2.138e+06 ∈ [168128,2137811] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2020 n_param=1.681e+05 ∈ [168128,2137811] |
| 🟢 OK | ikincil_aralik | multivae-varsayilan/s2021 n_param=2.138e+06 ∈ [168128,2137811] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2021 n_param=1.681e+05 ∈ [168128,2137811] |
| 🟢 OK | ikincil_aralik | multivae-varsayilan/s2020 epoch_sayisi=128 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2020 epoch_sayisi=62 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | multivae-varsayilan/s2021 epoch_sayisi=90 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2021 epoch_sayisi=76 ∈ [1,300] |
