# Beklenti Kapısı — kuyruk `tur1-v2` aşama 2 → **GEÇTİ**
*2026-10-10 04:29* · metrik `valid_recall@10` (max) · beklenti: `tur1-v2.beklenti.json` · 8 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| itemknn-varsayilan | 2 | 0.2071 | 0.2058, 0.2083 | 12.9 |
| bpr-varsayilan | 2 | 0.2136 | 0.2085, 0.2187 | 48.9 |
| neumf-varsayilan | 2 | 0.2112 | 0.2141, 0.2082 | 133.9 |
| lightgcn-varsayilan | 2 | 0.1817 | 0.1626, 0.2009 | 265.4 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | farkli_seedler_farkli | itemknn-varsayilan: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | bpr-varsayilan: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | neumf-varsayilan: seed'ler farklı |
| 🟢 OK | farkli_seedler_farkli | lightgcn-varsayilan: seed'ler farklı |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟢 OK | min_kosum | 8 başarılı koşum (en az 8) |
| 🟢 OK | aralik | itemknn-varsayilan: ort 0.2071 ∈ [0.1, 0.28] (ALT: Pop referansı valid R@10 0.1153 ± 0.0057 (hata-analizi §0, kişiselleştirmesiz) − 2 std ≈ 0.104 → 0.10. Öğrenen bir modelin Pop'un altına düşmesi teşhis gerektirir (Dacrema 2019 bunun gerçek de olabileceğini gösterir; teşhis 'gerçek' derse beklenti kaynakla düzeltilir, gevşetilmez). ÜST: literatur-cipa §5 mutlak test tavanı 0.30 − resmî koşumlardaki valid/test farkının alt ucu 0.020 (§6.7) = 0.28 (türetilmiş).) |
| 🟢 OK | aralik | bpr-varsayilan: ort 0.2136 ∈ [0.1, 0.28] (ALT: Pop referansı valid R@10 0.1153 ± 0.0057 (hata-analizi §0, kişiselleştirmesiz) − 2 std ≈ 0.104 → 0.10. Öğrenen bir modelin Pop'un altına düşmesi teşhis gerektirir (Dacrema 2019 bunun gerçek de olabileceğini gösterir; teşhis 'gerçek' derse beklenti kaynakla düzeltilir, gevşetilmez). ÜST: literatur-cipa §5 mutlak test tavanı 0.30 − resmî koşumlardaki valid/test farkının alt ucu 0.020 (§6.7) = 0.28 (türetilmiş).) |
| 🟢 OK | aralik | neumf-varsayilan: ort 0.2112 ∈ [0.1, 0.28] (ALT: Pop referansı valid R@10 0.1153 ± 0.0057 (hata-analizi §0, kişiselleştirmesiz) − 2 std ≈ 0.104 → 0.10. Öğrenen bir modelin Pop'un altına düşmesi teşhis gerektirir (Dacrema 2019 bunun gerçek de olabileceğini gösterir; teşhis 'gerçek' derse beklenti kaynakla düzeltilir, gevşetilmez). ÜST: literatur-cipa §5 mutlak test tavanı 0.30 − resmî koşumlardaki valid/test farkının alt ucu 0.020 (§6.7) = 0.28 (türetilmiş).) |
| 🟢 OK | aralik | lightgcn-varsayilan: ort 0.1817 ∈ [0.1, 0.28] (ALT: Pop referansı valid R@10 0.1153 ± 0.0057 (hata-analizi §0, kişiselleştirmesiz) − 2 std ≈ 0.104 → 0.10. Öğrenen bir modelin Pop'un altına düşmesi teşhis gerektirir (Dacrema 2019 bunun gerçek de olabileceğini gösterir; teşhis 'gerçek' derse beklenti kaynakla düzeltilir, gevşetilmez). ÜST: literatur-cipa §5 mutlak test tavanı 0.30 − resmî koşumlardaki valid/test farkının alt ucu 0.020 (§6.7) = 0.28 (türetilmiş).) |
| 🟢 OK | aralik | bpr-varsayilan: ort 0.2136 ∈ [0.2126, 0.2146] (Determinizm: K3 koşumları 20261010-000058_bpr-varsayilan_s2020 = 0.2085 ve 20261010-000144_bpr-varsayilan_s2021 = 0.2187, ortalama 0.2136 ± 0.001. Aynı konfig ve seed, CPU, reproducibility=True; K3'te bit-bit tekrar gözlendi. Dışarı çıkış = ortam/sürüm kayması → bu kuyruğun bütün Δ'ları şüpheli olur) |
| 🟢 OK | yon_vs | itemknn-varsayilan vs bpr-varsayilan: yönlü fark -0.00655, beklenen + (en az -0.02) |
| 🟢 OK | tavan | itemknn-varsayilan vs bpr-varsayilan: kazanç -0.00655 ≤ tavan 0.06  |
| 🟢 OK | yon_vs | neumf-varsayilan vs bpr-varsayilan: yönlü fark -0.00245, beklenen - (en az -0.02) |
| 🟢 OK | tavan | neumf-varsayilan vs bpr-varsayilan: kazanç -0.00245 ≤ tavan 0.04  |
| 🟢 OK | sure_orani | itemknn-varsayilan/bpr-varsayilan süre oranı 0.26 ≤ 40.0 |
| 🟢 OK | sure_orani | neumf-varsayilan/bpr-varsayilan süre oranı 2.74 ≤ 40.0 |
| 🟢 OK | sure_orani | lightgcn-varsayilan/bpr-varsayilan süre oranı 5.43 ≤ 40.0 |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan/s2020 egitim_sure_sn=1.18 ∈ [0.01,1800] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2020 egitim_sure_sn=35.6 ∈ [0.01,1800] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan/s2020 egitim_sure_sn=145.8 ∈ [0.01,1800] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan/s2020 egitim_sure_sn=104.1 ∈ [0.01,1800] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan/s2021 egitim_sure_sn=1.43 ∈ [0.01,1800] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2021 egitim_sure_sn=42.36 ∈ [0.01,1800] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan/s2021 egitim_sure_sn=94.16 ∈ [0.01,1800] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan/s2021 egitim_sure_sn=406.2 ∈ [0.01,1800] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan/s2021 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan/s2021 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan/s2020 n_param=1 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2020 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan/s2020 n_param=3.612e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan/s2020 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan/s2021 n_param=1 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2021 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan/s2021 n_param=3.612e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan/s2021 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan/s2020 epoch_sayisi=1 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2020 epoch_sayisi=62 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan/s2020 epoch_sayisi=43 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan/s2020 epoch_sayisi=26 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan/s2021 epoch_sayisi=1 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan/s2021 epoch_sayisi=76 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan/s2021 epoch_sayisi=27 ∈ [1,300] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan/s2021 epoch_sayisi=91 ∈ [1,300] |
| 🟢 OK | aralik | lightgcn-varsayilan: ort 0.1817 ∈ [0.14, 0.24] (sonuclar/teshis-lightgcn-erken-durma.md: varsayılan durdurma LightGCN'i epoch 14–95'te kesiyor (0.163 / 0.201); üst sınır uzun eğitim eğrisinin ~200 epoch değeri) |
