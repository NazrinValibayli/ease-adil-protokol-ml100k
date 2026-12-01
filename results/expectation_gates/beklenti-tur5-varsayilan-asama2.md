# Beklenti Kapısı — kuyruk `tur5-varsayilan` aşama 2 → **GEÇTİ**
*2026-10-12 14:28* · metrik `valid_recall@10` (max) · beklenti: `tur5-varsayilan.beklenti.json` · 4 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| ease-varsayilan | 2 | 0.2453 | 0.2389, 0.2517 | 12.8 |
| bpr-varsayilan | 2 | 0.2136 | 0.2085, 0.2187 | 72.1 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | farkli_seedler_farkli | ease-varsayilan: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | bpr-varsayilan: seed'ler farklı |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟢 OK | min_kosum | 4 başarılı koşum (en az 4) |
| 🟢 OK | aralik | ease-varsayilan: ort 0.2453 ∈ [0.1, 0.28] (ALT: Pop referansı valid R@10 0.1153 − 2 std ≈ 0.10 (hata-analizi §0). ÜST: H11 'Mutlak valid R@10 > 0.28 → İNCELE' (literatur-cipa §5 mutlak tavanı 0.30 − 0.02)) |
| 🟢 OK | aralik | bpr-varsayilan: ort 0.2136 ∈ [0.1, 0.28] (ALT: Pop referansı valid R@10 0.1153 − 2 std ≈ 0.10 (hata-analizi §0). ÜST: H11 'Mutlak valid R@10 > 0.28 → İNCELE' (literatur-cipa §5 mutlak tavanı 0.30 − 0.02)) |
| 🟢 OK | aralik | bpr-varsayilan: ort 0.2136 ∈ [0.2126, 0.2146] (Determinizm: bpr-varsayilan s2020 0.2085 / s2021 0.2187 (K3, tur1, tur1-v2, tur2'de bit-bit aynı), ortalama 0.2136 ± 0.001. Dışarı çıkış = ortam kayması) |
| 🟢 OK | yon_vs | ease-varsayilan vs bpr-varsayilan: yönlü fark +0.0317, beklenen + (en az -0.005) |
| 🟢 OK | tavan | ease-varsayilan vs bpr-varsayilan: kazanç +0.0317 ≤ tavan 0.06  |
| 🟢 OK | sure_orani | ease-varsayilan/bpr-varsayilan süre oranı 0.18 ≤ 3.0 |
| 🟢 OK | ikincil_aralik | ease-varsayilan/s2020 egitim_sure_sn=0.69 ∈ [0.01,1800] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2020 egitim_sure_sn=53.54 ∈ [0.01,1800] |
| 🟢 OK | ikincil_aralik | ease-varsayilan/s2021 egitim_sure_sn=1.06 ∈ [0.01,1800] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2021 egitim_sure_sn=67.32 ∈ [0.01,1800] |
| 🟢 OK | ikincil_aralik | ease-varsayilan/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | ease-varsayilan/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | ease-varsayilan/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | ease-varsayilan/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | ease-varsayilan/s2020 n_param=1 ∈ [1,168128] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2020 n_param=1.681e+05 ∈ [1,168128] |
| 🟢 OK | ikincil_aralik | ease-varsayilan/s2021 n_param=1 ∈ [1,168128] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2021 n_param=1.681e+05 ∈ [1,168128] |
| 🟢 OK | ikincil_aralik | ease-varsayilan/s2020 epoch_sayisi=1 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2020 epoch_sayisi=62 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | ease-varsayilan/s2021 epoch_sayisi=1 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2021 epoch_sayisi=76 ∈ [1,300] |
