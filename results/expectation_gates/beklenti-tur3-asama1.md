# Beklenti Kapısı — kuyruk `tur3` aşama 1 → **GEÇTİ**
*2026-10-10 10:04* · metrik `valid_recall@10` (max) · beklenti: `tur3.beklenti.json` · 3 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| bpr-ayarli-kisa | 1 | 0.1019 | 0.1019 | 18.2 |
| itemknn-ayarli-kisa | 1 | 0.2041 | 0.2041 | 22.2 |
| neumf-ayarli-kisa | 1 | 0.1161 | 0.1161 | 31.5 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | aralik | bpr-ayarli-kisa: ort 0.1019 ∈ [0.0, 1.0] (Recall@10 metrik tanımı gereği [0,1]) |
| 🟢 OK | aralik | itemknn-ayarli-kisa: ort 0.2041 ∈ [0.0, 1.0] (Recall@10 metrik tanımı gereği [0,1]) |
| 🟢 OK | aralik | neumf-ayarli-kisa: ort 0.1161 ∈ [0.0, 1.0] (Recall@10 metrik tanımı gereği [0,1]) |
| 🟢 OK | min_kosum | 3 başarılı koşum (en az 3) |
| 🟢 OK | ikincil_aralik | bpr-ayarli-kisa/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli-kisa/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-ayarli-kisa/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli-kisa/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli-kisa/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-ayarli-kisa/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli-kisa/s2020 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli-kisa/s2020 n_param=1 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | neumf-ayarli-kisa/s2020 n_param=3.612e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | bpr-ayarli-kisa/s2020 epoch_sayisi=3 ∈ [1,3] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli-kisa/s2020 epoch_sayisi=1 ∈ [1,3] |
| 🟢 OK | ikincil_aralik | neumf-ayarli-kisa/s2020 epoch_sayisi=3 ∈ [1,3] |
| 🟢 OK | ikincil_aralik | bpr-ayarli-kisa/s2020 egitim_sure_sn=2.93 ∈ [0.01,120] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli-kisa/s2020 egitim_sure_sn=2.42 ∈ [0.01,120] |
| 🟢 OK | ikincil_aralik | neumf-ayarli-kisa/s2020 egitim_sure_sn=12.6 ∈ [0.01,120] |
| 🟢 OK | ikincil_aralik | bpr-ayarli-kisa/s2020 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli-kisa/s2020 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | neumf-ayarli-kisa/s2020 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | bpr-ayarli-kisa/s2020 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | itemknn-ayarli-kisa/s2020 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | neumf-ayarli-kisa/s2020 arama_seed=2019 ∈ [2019,2019] |
