# Beklenti Kapısı — kuyruk `k3-baseline` aşama 2 → **GEÇTİ**
*2026-10-09 23:57* · metrik `valid_recall@10` (max) · beklenti: `k3-baseline.beklenti.json` · 4 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| baseline-kisa | 2 | 0.1692 | 0.1577, 0.1806 | 20.2 |
| bpr-varsayilan-kisa | 2 | 0.1832 | 0.181, 0.1854 | 21.3 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | farkli_seedler_farkli | baseline-kisa: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | bpr-varsayilan-kisa: seed'ler farklı |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟢 OK | aralik | baseline-kisa: ort 0.1692 ∈ [0.03, 0.2495] (ALT: kısaltılmış eğitim (20 epoch; literatür logunda en iyi epoch 85 ve epoch 0 valid MRR@10 = 0.0205, RecBole v1.2.1 general.rst) çıpanın çok altında kalabilir → alt sınır yalnız 'öğreniyor' kanıtı: tam sıralamada rastgele öneri Recall@10 ≈ 10/(1682−86) ≈ 0.0063 (türetilmiş; 86 = kullanıcı başı ortalama train etkileşimi), alt sınır bunun ~5 katı. ÜST: literatür valid R@10 üst 0.2195 + 2×tolerans 0.015 = 0.2495 (notlar/literatur-cipa.md §3 KIRMIZI-üstü sınırı); kısaltılmış eğitimin tam eğitimin literatür değerini aşması sızıntı/protokol şüphesidir.) |
| 🟢 OK | aralik | bpr-varsayilan-kisa: ort 0.1832 ∈ [0.03, 0.2495] (ALT: kısaltılmış eğitim (20 epoch; literatür logunda en iyi epoch 85 ve epoch 0 valid MRR@10 = 0.0205, RecBole v1.2.1 general.rst) çıpanın çok altında kalabilir → alt sınır yalnız 'öğreniyor' kanıtı: tam sıralamada rastgele öneri Recall@10 ≈ 10/(1682−86) ≈ 0.0063 (türetilmiş; 86 = kullanıcı başı ortalama train etkileşimi), alt sınır bunun ~5 katı. ÜST: literatür valid R@10 üst 0.2195 + 2×tolerans 0.015 = 0.2495 (notlar/literatur-cipa.md §3 KIRMIZI-üstü sınırı); kısaltılmış eğitimin tam eğitimin literatür değerini aşması sızıntı/protokol şüphesidir.) |
| 🟢 OK | sure_orani | bpr-varsayilan-kisa/baseline-kisa süre oranı 1.05 ≤ 3.0 |
| 🟢 OK | ikincil_aralik | baseline-kisa/s2020 egitim_sure_sn=11.18 ∈ [0.5,600] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-kisa/s2020 egitim_sure_sn=11.15 ∈ [0.5,600] |
| 🟢 OK | ikincil_aralik | baseline-kisa/s2021 egitim_sure_sn=9.46 ∈ [0.5,600] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-kisa/s2021 egitim_sure_sn=11.58 ∈ [0.5,600] |
| 🟢 OK | ikincil_aralik | baseline-kisa/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-kisa/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline-kisa/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-kisa/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline-kisa/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-kisa/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline-kisa/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-kisa/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline-kisa/s2020 n_param=1.681e+05 ∈ [168128,168128] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-kisa/s2020 n_param=1.681e+05 ∈ [168128,168128] |
| 🟢 OK | ikincil_aralik | baseline-kisa/s2021 n_param=1.681e+05 ∈ [168128,168128] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-kisa/s2021 n_param=1.681e+05 ∈ [168128,168128] |
| 🟢 OK | ikincil_aralik | baseline-kisa/s2020 epoch_sayisi=20 ∈ [1,20] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-kisa/s2020 epoch_sayisi=20 ∈ [1,20] |
| 🟢 OK | ikincil_aralik | baseline-kisa/s2021 epoch_sayisi=20 ∈ [1,20] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-kisa/s2021 epoch_sayisi=20 ∈ [1,20] |
