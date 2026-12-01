# Beklenti Kapısı — kuyruk `tur3` aşama 3 → **GEÇTİ**
*2026-10-10 10:52* · metrik `valid_recall@10` (max) · beklenti: `tur3.beklenti.json` · 15 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| bpr-ayarli | 3 | 0.2301 | 0.224, 0.2369, 0.2295 | 104.7 |
| itemknn-ayarli | 3 | 0.2158 | 0.2092, 0.2201, 0.218 | 19.7 |
| neumf-ayarli | 3 | 0.2084 | 0.2028, 0.2159, 0.2066 | 279.1 |
| bpr-varsayilan-r10 | 3 | 0.2184 | 0.2142, 0.2212, 0.2199 | 74.0 |
| itemknn-varsayilan-r10 | 3 | 0.2078 | 0.2011, 0.2148, 0.2074 | 18.5 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | farkli_seedler_farkli | bpr-ayarli: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | itemknn-ayarli: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | neumf-ayarli: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | bpr-varsayilan-r10: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | itemknn-varsayilan-r10: seed'ler farklı |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟢 OK | min_kosum | 15 başarılı koşum (en az 15) |
| 🟢 OK | aralik | bpr-ayarli: ort 0.2301 ∈ [0.1, 0.28] (aşama 2 ile aynı) |
| 🟢 OK | aralik | itemknn-ayarli: ort 0.2158 ∈ [0.1, 0.28] (aşama 2 ile aynı) |
| 🟢 OK | aralik | neumf-ayarli: ort 0.2084 ∈ [0.1, 0.28] (aşama 2 ile aynı) |
| 🟢 OK | aralik | bpr-varsayilan-r10: ort 0.2184 ∈ [0.1, 0.28] (aşama 2 ile aynı) |
| 🟢 OK | aralik | itemknn-varsayilan-r10: ort 0.2078 ∈ [0.1, 0.28] (aşama 2 ile aynı) |
| 🟢 OK | tavan | bpr-ayarli vs bpr-varsayilan-r10: kazanç +0.0117 ≤ tavan 0.05  |
| 🟢 OK | tavan | itemknn-ayarli vs itemknn-varsayilan-r10: kazanç +0.008 ≤ tavan 0.03  |
| 🟢 OK | tavan | neumf-ayarli vs bpr-ayarli: kazanç -0.0217 ≤ tavan 0.04  |
| 🟢 OK | sure_orani | bpr-ayarli/bpr-varsayilan-r10 süre oranı 1.41 ≤ 40.0 |
| 🟢 OK | sure_orani | itemknn-ayarli/bpr-varsayilan-r10 süre oranı 0.27 ≤ 40.0 |
| 🟢 OK | sure_orani | neumf-ayarli/bpr-varsayilan-r10 süre oranı 3.77 ≤ 40.0 |
| 🟢 OK | sure_orani | itemknn-varsayilan-r10/bpr-varsayilan-r10 süre oranı 0.25 ≤ 40.0 |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2022 egitim_sure_sn=76.75 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2022 egitim_sure_sn=2.8 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2022 egitim_sure_sn=276.8 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2022 egitim_sure_sn=57.1 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-r10/s2022 egitim_sure_sn=2 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2023 egitim_sure_sn=99.35 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2023 egitim_sure_sn=2.69 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2023 egitim_sure_sn=292.2 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2023 egitim_sure_sn=58.59 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-r10/s2023 egitim_sure_sn=2.14 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2024 egitim_sure_sn=97.34 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2024 egitim_sure_sn=2.46 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2024 egitim_sure_sn=210.9 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2024 egitim_sure_sn=66.61 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-r10/s2024 egitim_sure_sn=2.03 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2022 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2022 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2022 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2022 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-r10/s2022 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2023 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2023 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2023 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2023 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-r10/s2023 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2024 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2024 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2024 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2024 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-r10/s2024 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2022 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2022 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2022 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2022 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-r10/s2022 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2023 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2023 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2023 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2023 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-r10/s2023 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2024 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2024 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2024 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2024 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-r10/s2024 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2022 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2022 n_param=1 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2022 n_param=3.612e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2022 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-r10/s2022 n_param=1 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2023 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2023 n_param=1 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2023 n_param=3.612e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2023 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-r10/s2023 n_param=1 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2024 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2024 n_param=1 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2024 n_param=3.612e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2024 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-r10/s2024 n_param=1 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2022 epoch_sayisi=101 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2022 epoch_sayisi=1 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2022 epoch_sayisi=64 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2022 epoch_sayisi=77 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-r10/s2022 epoch_sayisi=1 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2023 epoch_sayisi=118 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2023 epoch_sayisi=1 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2023 epoch_sayisi=64 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2023 epoch_sayisi=76 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-r10/s2023 epoch_sayisi=1 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2024 epoch_sayisi=116 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2024 epoch_sayisi=1 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2024 epoch_sayisi=50 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2024 epoch_sayisi=88 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-r10/s2024 epoch_sayisi=1 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2022 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2022 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2022 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2023 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2023 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2023 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2024 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2024 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2024 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2022 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2022 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2022 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2023 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2023 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2023 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | bpr-ayarli/s2024 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli/s2024 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | neumf-ayarli/s2024 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | aralik | bpr-varsayilan-r10: ort 0.2184 ∈ [0.21743, 0.21943] (ort=0.21843 run'lar 20261010-080630_bpr-varsayilan-r10_s2022, 20261010-081234_bpr-varsayilan-r10_s2023, 20261010-082319_bpr-varsayilan-r10_s2024; determinizm/eşdeğerlik (şef, tur3 başlamadan)) |
| 🟢 OK | aralik | itemknn-varsayilan-r10: ort 0.2078 ∈ [0.20727, 0.20827] (ort=0.20777 run'lar 20261010-042950_itemknn-varsayilan_s2022, 20261010-044124_itemknn-varsayilan_s2023, 20261010-073407_itemknn-varsayilan_s2024; determinizm/eşdeğerlik (şef, tur3 başlamadan)) |
