# Beklenti Kapısı — kuyruk `tur3` aşama 2 → **GEÇTİ**
*2026-10-10 10:27* · metrik `valid_recall@10` (max) · beklenti: `tur3.beklenti.json` · 12 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| bpr-ayarli | 2 | 0.2313 | 0.226, 0.2365 | 112.2 |
| itemknn-ayarli | 2 | 0.2148 | 0.2041, 0.2256 | 20.8 |
| neumf-ayarli | 2 | 0.2161 | 0.217, 0.2151 | 271.0 |
| bpr-varsayilan-r10 | 2 | 0.2197 | 0.2192, 0.2201 | 76.7 |
| itemknn-varsayilan-r10 | 2 | 0.2071 | 0.2058, 0.2083 | 18.9 |
| neumf-varsayilan-r10 | 2 | 0.2162 | 0.2172, 0.2153 | 186.2 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | farkli_seedler_farkli | bpr-ayarli: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | itemknn-ayarli: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | neumf-ayarli: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | bpr-varsayilan-r10: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | itemknn-varsayilan-r10: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | neumf-varsayilan-r10: seed'ler farklı |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟢 OK | min_kosum | 12 başarılı koşum (en az 12) |
| 🟢 OK | aralik | bpr-ayarli: ort 0.2313 ∈ [0.1, 0.28] (Pop referansı − 2 std ≈ 0.10 (hata-analizi §0); mutlak tavan 0.30 − 0.02 = 0.28 (literatur-cipa §5, §6.7; türetilmiş)) |
| 🟢 OK | aralik | itemknn-ayarli: ort 0.2148 ∈ [0.1, 0.28] (Pop referansı − 2 std ≈ 0.10 (hata-analizi §0); mutlak tavan 0.30 − 0.02 = 0.28 (literatur-cipa §5, §6.7; türetilmiş)) |
| 🟢 OK | aralik | neumf-ayarli: ort 0.2161 ∈ [0.1, 0.28] (Pop referansı − 2 std ≈ 0.10 (hata-analizi §0); mutlak tavan 0.30 − 0.02 = 0.28 (literatur-cipa §5, §6.7; türetilmiş)) |
| 🟢 OK | aralik | bpr-varsayilan-r10: ort 0.2197 ∈ [0.1, 0.28] (Pop referansı − 2 std ≈ 0.10 (hata-analizi §0); mutlak tavan 0.30 − 0.02 = 0.28 (literatur-cipa §5, §6.7; türetilmiş)) |
| 🟢 OK | aralik | itemknn-varsayilan-r10: ort 0.2071 ∈ [0.1, 0.28] (Pop referansı − 2 std ≈ 0.10 (hata-analizi §0); mutlak tavan 0.30 − 0.02 = 0.28 (literatur-cipa §5, §6.7; türetilmiş)) |
| 🟢 OK | aralik | neumf-varsayilan-r10: ort 0.2162 ∈ [0.1, 0.28] (Pop referansı − 2 std ≈ 0.10 (hata-analizi §0); mutlak tavan 0.30 − 0.02 = 0.28 (literatur-cipa §5, §6.7; türetilmiş)) |
| 🟢 OK | yon_vs | bpr-ayarli vs bpr-varsayilan-r10: yönlü fark +0.0116, beklenen + (en az -0.015) |
| 🟢 OK | tavan | bpr-ayarli vs bpr-varsayilan-r10: kazanç +0.0116 ≤ tavan 0.05  |
| 🟢 OK | yon_vs | itemknn-ayarli vs itemknn-varsayilan-r10: yönlü fark +0.0078, beklenen + (en az -0.015) |
| 🟢 OK | tavan | itemknn-ayarli vs itemknn-varsayilan-r10: kazanç +0.0078 ≤ tavan 0.03  |
| 🟢 OK | yon_vs | neumf-ayarli vs neumf-varsayilan-r10: yönlü fark -0.0002, beklenen + (en az -0.005) |
| 🟢 OK | tavan | neumf-ayarli vs neumf-varsayilan-r10: kazanç -0.0002 ≤ tavan 0.08  |
| 🟢 OK | tavan | neumf-ayarli vs bpr-ayarli: kazanç -0.0152 ≤ tavan 0.04  |
| 🟢 OK | sure_orani | bpr-ayarli/bpr-varsayilan-r10 süre oranı 1.46 ≤ 40.0 |
| 🟢 OK | sure_orani | itemknn-ayarli/bpr-varsayilan-r10 süre oranı 0.27 ≤ 40.0 |
| 🟢 OK | sure_orani | neumf-ayarli/bpr-varsayilan-r10 süre oranı 3.53 ≤ 40.0 |
| 🟢 OK | sure_orani | itemknn-varsayilan-r10/bpr-varsayilan-r10 süre oranı 0.25 ≤ 40.0 |
| 🟢 OK | sure_orani | neumf-varsayilan-r10/bpr-varsayilan-r10 süre oranı 2.43 ≤ 40.0 |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 egitim_sure_sn=102.8 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2020 egitim_sure_sn=2.68 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2020 egitim_sure_sn=252.9 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2020 egitim_sure_sn=73.18 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-r10/s2020 egitim_sure_sn=2.22 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2020 egitim_sure_sn=146.4 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 egitim_sure_sn=95.57 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2021 egitim_sure_sn=2.64 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2021 egitim_sure_sn=251.4 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2021 egitim_sure_sn=52.86 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-r10/s2021 egitim_sure_sn=2.04 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2021 egitim_sure_sn=188.1 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-r10/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-r10/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-r10/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-r10/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2020 n_param=1 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2020 n_param=3.612e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2020 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-r10/s2020 n_param=1 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2020 n_param=3.612e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2021 n_param=1 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2021 n_param=3.612e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2021 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-r10/s2021 n_param=1 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2021 n_param=3.612e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 epoch_sayisi=133 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2020 epoch_sayisi=1 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2020 epoch_sayisi=58 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2020 epoch_sayisi=92 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-r10/s2020 epoch_sayisi=1 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2020 epoch_sayisi=32 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 epoch_sayisi=126 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2021 epoch_sayisi=1 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2021 epoch_sayisi=56 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2021 epoch_sayisi=68 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-r10/s2021 epoch_sayisi=1 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2021 epoch_sayisi=42 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2020 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2020 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2021 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2021 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2020 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2020 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2020 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2021 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2021 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2021 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | aralik | bpr-varsayilan-r10: ort 0.2197 ∈ [0.21865, 0.22065] (ort=0.21965 run'lar 20261010-074712_bpr-varsayilan-r10_s2020, 20261010-080022_bpr-varsayilan-r10_s2021; determinizm/eşdeğerlik (şef, tur3 başlamadan)) |
| 🟢 OK | aralik | itemknn-varsayilan-r10: ort 0.2071 ∈ [0.20655, 0.20755] (ort=0.20705 run'lar 20261010-041424_itemknn-varsayilan_s2020, 20261010-041959_itemknn-varsayilan_s2021; determinizm/eşdeğerlik (şef, tur3 başlamadan)) |
| 🟢 OK | aralik | neumf-varsayilan-r10: ort 0.2162 ∈ [0.21525, 0.21725] (ort=0.21625 run'lar 20261010-075732_neumf-varsayilan-r10_s2020, 20261010-080329_neumf-varsayilan-r10_s2021; determinizm/eşdeğerlik (şef, tur3 başlamadan)) |
