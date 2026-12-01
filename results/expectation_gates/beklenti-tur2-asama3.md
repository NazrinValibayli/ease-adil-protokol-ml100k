# Beklenti Kapısı — kuyruk `tur2` aşama 3 → **GEÇTİ**
*2026-10-10 08:28* · metrik `valid_recall@10` (max) · beklenti: `tur2.beklenti.json` · 12 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| bpr-varsayilan | 3 | 0.2107 | 0.1987, 0.2215, 0.2119 | 50.0 |
| bpr-varsayilan-r10 | 3 | 0.2184 | 0.2142, 0.2212, 0.2199 | 55.0 |
| lightgcn-varsayilan-r10 | 3 | 0.1794 | 0.1599, 0.2075, 0.1709 | 216.0 |
| neumf-varsayilan-r10 | 3 | 0.2087 | 0.2036, 0.2187, 0.2037 | 125.9 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | farkli_seedler_farkli | bpr-varsayilan: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | bpr-varsayilan-r10: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | lightgcn-varsayilan-r10: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | neumf-varsayilan-r10: seed'ler farklı |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟢 OK | min_kosum | 12 başarılı koşum (en az 12) |
| 🟢 OK | aralik | bpr-varsayilan: ort 0.2107 ∈ [0.1, 0.28] (aşama 2 ile aynı) |
| 🟢 OK | aralik | bpr-varsayilan-r10: ort 0.2184 ∈ [0.1, 0.28] (aşama 2 ile aynı) |
| 🟢 OK | aralik | lightgcn-varsayilan-r10: ort 0.1794 ∈ [0.1, 0.28] (aşama 2 ile aynı) |
| 🟢 OK | aralik | neumf-varsayilan-r10: ort 0.2087 ∈ [0.1, 0.28] (aşama 2 ile aynı) |
| 🟢 OK | aralik | bpr-varsayilan: ort 0.2107 ∈ [0.2097, 0.2117] (Determinizm: K3 s2022 0.1987 (20261010-000238), s2023 0.2215 (-000311), s2024 0.2119 (-000419), ort. 0.2107 ± 0.001) |
| 🟢 OK | tavan | bpr-varsayilan-r10 vs bpr-varsayilan: kazanç +0.007733 ≤ tavan 0.02  |
| 🟢 OK | sure_orani | bpr-varsayilan-r10/bpr-varsayilan süre oranı 1.10 ≤ 40.0 |
| 🟢 OK | sure_orani | lightgcn-varsayilan-r10/bpr-varsayilan süre oranı 4.32 ≤ 40.0 |
| 🟢 OK | sure_orani | neumf-varsayilan-r10/bpr-varsayilan süre oranı 2.52 ≤ 40.0 |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2022 egitim_sure_sn=22.74 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2022 egitim_sure_sn=44.43 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10/s2022 egitim_sure_sn=123 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2022 egitim_sure_sn=93.09 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2023 egitim_sure_sn=56.47 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2023 egitim_sure_sn=43.38 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10/s2023 egitim_sure_sn=377 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2023 egitim_sure_sn=139.8 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2024 egitim_sure_sn=41.76 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2024 egitim_sure_sn=47.57 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10/s2024 egitim_sure_sn=116.3 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2024 egitim_sure_sn=101.5 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2022 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2022 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10/s2022 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2022 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2023 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2023 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10/s2023 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2023 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2024 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2024 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10/s2024 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2024 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2022 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2022 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10/s2022 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2022 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2023 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2023 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10/s2023 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2023 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2024 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2024 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10/s2024 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2024 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2022 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2022 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10/s2022 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2022 n_param=3.612e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2023 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2023 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10/s2023 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2023 n_param=3.612e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2024 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2024 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10/s2024 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2024 n_param=3.612e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2022 epoch_sayisi=42 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2022 epoch_sayisi=77 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10/s2022 epoch_sayisi=29 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2022 epoch_sayisi=28 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2023 epoch_sayisi=102 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2023 epoch_sayisi=76 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10/s2023 epoch_sayisi=95 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2023 epoch_sayisi=42 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2024 epoch_sayisi=71 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2024 epoch_sayisi=88 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10/s2024 epoch_sayisi=27 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2024 epoch_sayisi=27 ∈ [1,300] |
