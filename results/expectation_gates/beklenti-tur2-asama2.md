# Beklenti Kapısı — kuyruk `tur2` aşama 2 → **GEÇTİ**
*2026-10-10 08:05* · metrik `valid_recall@10` (max) · beklenti: `tur2.beklenti.json` · 8 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| bpr-varsayilan | 2 | 0.2136 | 0.2085, 0.2187 | 49.8 |
| bpr-varsayilan-r10 | 2 | 0.2197 | 0.2192, 0.2201 | 55.0 |
| lightgcn-varsayilan-r10 | 2 | 0.1925 | 0.2101, 0.1749 | 348.4 |
| neumf-varsayilan-r10 | 2 | 0.2162 | 0.2172, 0.2153 | 133.3 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | farkli_seedler_farkli | bpr-varsayilan: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | bpr-varsayilan-r10: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | lightgcn-varsayilan-r10: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | neumf-varsayilan-r10: seed'ler farklı |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟢 OK | min_kosum | 8 başarılı koşum (en az 8) |
| 🟢 OK | aralik | bpr-varsayilan: ort 0.2136 ∈ [0.1, 0.28] (ALT: Pop referansı valid R@10 0.1153 ± 0.0057 (hata-analizi §0) − 2 std ≈ 0.10. ÜST: literatur-cipa §5 mutlak test tavanı 0.30 − valid/test farkı 0.02 (§6.7) = 0.28 (türetilmiş). tur1 ile aynı) |
| 🟢 OK | aralik | bpr-varsayilan-r10: ort 0.2197 ∈ [0.1, 0.28] (ALT: Pop referansı valid R@10 0.1153 ± 0.0057 (hata-analizi §0) − 2 std ≈ 0.10. ÜST: literatur-cipa §5 mutlak test tavanı 0.30 − valid/test farkı 0.02 (§6.7) = 0.28 (türetilmiş). tur1 ile aynı) |
| 🟢 OK | aralik | lightgcn-varsayilan-r10: ort 0.1925 ∈ [0.1, 0.28] (ALT: Pop referansı valid R@10 0.1153 ± 0.0057 (hata-analizi §0) − 2 std ≈ 0.10. ÜST: literatur-cipa §5 mutlak test tavanı 0.30 − valid/test farkı 0.02 (§6.7) = 0.28 (türetilmiş). tur1 ile aynı) |
| 🟢 OK | aralik | neumf-varsayilan-r10: ort 0.2162 ∈ [0.1, 0.28] (ALT: Pop referansı valid R@10 0.1153 ± 0.0057 (hata-analizi §0) − 2 std ≈ 0.10. ÜST: literatur-cipa §5 mutlak test tavanı 0.30 − valid/test farkı 0.02 (§6.7) = 0.28 (türetilmiş). tur1 ile aynı) |
| 🟢 OK | aralik | bpr-varsayilan: ort 0.2136 ∈ [0.2126, 0.2146] (Determinizm: K3 koşumları 20261010-000058_bpr-varsayilan_s2020 = 0.2085, 20261010-000144_bpr-varsayilan_s2021 = 0.2187, ort. 0.2136 ± 0.001 (tur1.beklenti ile aynı kaynak)) |
| 🟢 OK | yon_vs | bpr-varsayilan-r10 vs bpr-varsayilan: yönlü fark +0.00605, beklenen + (en az -0.002) |
| 🟢 OK | tavan | bpr-varsayilan-r10 vs bpr-varsayilan: kazanç +0.00605 ≤ tavan 0.02  |
| 🟢 OK | sure_orani | bpr-varsayilan-r10/bpr-varsayilan süre oranı 1.10 ≤ 40.0 |
| 🟢 OK | sure_orani | lightgcn-varsayilan-r10/bpr-varsayilan süre oranı 7.00 ≤ 40.0 |
| 🟢 OK | sure_orani | neumf-varsayilan-r10/bpr-varsayilan süre oranı 2.68 ≤ 40.0 |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2020 egitim_sure_sn=37.81 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2020 egitim_sure_sn=53.68 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10/s2020 egitim_sure_sn=545.5 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2020 egitim_sure_sn=105 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2021 egitim_sure_sn=41.49 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2021 egitim_sure_sn=36.89 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10/s2021 egitim_sure_sn=130.4 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2021 egitim_sure_sn=134.8 ∈ [0.01,2700] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2020 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2020 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10/s2020 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2020 n_param=3.612e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2021 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2021 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10/s2021 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2021 n_param=3.612e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2020 epoch_sayisi=62 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2020 epoch_sayisi=92 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10/s2020 epoch_sayisi=133 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2020 epoch_sayisi=32 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2021 epoch_sayisi=76 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10/s2021 epoch_sayisi=68 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10/s2021 epoch_sayisi=32 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10/s2021 epoch_sayisi=42 ∈ [1,300] |
| 🟢 OK | aralik | lightgcn-varsayilan-r10: ort 0.1925 ∈ [0.17975, 0.20675] (M_L=ort(tur1-v2 lightgcn-varsayilan s2020 20261010-041805=0.1626, s2021 20261010-042253=0.2009)=0.18175; alt H05 mekanik Δ≥0 (−0.002 pay), üst H05 tavanı +0.025) |
| 🟢 OK | aralik | neumf-varsayilan-r10: ort 0.2162 ∈ [0.20915, 0.23115] (M_N=ort(tur1-v2 neumf-varsayilan s2020 20261010-041523=0.2141, s2021 20261010-042105=0.2082)=0.21115; alt H06 mekanik Δ≥0, üst H06 tavanı +0.020) |
