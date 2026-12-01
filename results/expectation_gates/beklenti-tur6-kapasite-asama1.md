# Beklenti Kapısı — kuyruk `tur6-kapasite` aşama 1 → **GEÇTİ**
*2026-10-14 22:31* · metrik `valid_recall@10` (max) · beklenti: `tur6-kapasite.beklenti.json` · 4 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| bpr-ayarli-d128-kisa | 1 | 0.1214 | 0.1214 | 53.4 |
| bpr-ayarli-d256-kisa | 1 | 0.1309 | 0.1309 | 14.6 |
| lightgcn-ayarli-d128-kisa | 1 | 0.1263 | 0.1263 | 37.1 |
| lightgcn-ayarli-d256-kisa | 1 | 0.1444 | 0.1444 | 51.2 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | aralik | bpr-ayarli-d128-kisa: ort 0.1214 ∈ [0.0, 1.0] (Recall@10 metrik tanımı gereği [0,1]) |
| 🟢 OK | aralik | bpr-ayarli-d256-kisa: ort 0.1309 ∈ [0.0, 1.0] (Recall@10 metrik tanımı gereği [0,1]) |
| 🟢 OK | aralik | lightgcn-ayarli-d128-kisa: ort 0.1263 ∈ [0.0, 1.0] (Recall@10 metrik tanımı gereği [0,1]) |
| 🟢 OK | aralik | lightgcn-ayarli-d256-kisa: ort 0.1444 ∈ [0.0, 1.0] (Recall@10 metrik tanımı gereği [0,1]) |
| 🟢 OK | min_kosum | 4 başarılı koşum (en az 4) |
| 🟢 OK | ikincil_aralik | bpr-ayarli-d128-kisa/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli-d256-kisa/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli-d128-kisa/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli-d256-kisa/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli-d128-kisa/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli-d256-kisa/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli-d128-kisa/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli-d256-kisa/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-ayarli-d128-kisa/s2020 n_param=3.363e+05 ∈ [336256,672512] |
| 🟢 OK | ikincil_aralik | bpr-ayarli-d256-kisa/s2020 n_param=6.725e+05 ∈ [336256,672512] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli-d128-kisa/s2020 n_param=3.363e+05 ∈ [336256,672512] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli-d256-kisa/s2020 n_param=6.725e+05 ∈ [336256,672512] |
| 🟢 OK | ikincil_aralik | bpr-ayarli-d128-kisa/s2020 epoch_sayisi=3 ∈ [1,3] |
| 🟢 OK | ikincil_aralik | bpr-ayarli-d256-kisa/s2020 epoch_sayisi=3 ∈ [1,3] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli-d128-kisa/s2020 epoch_sayisi=3 ∈ [1,3] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli-d256-kisa/s2020 epoch_sayisi=3 ∈ [1,3] |
| 🟢 OK | ikincil_aralik | bpr-ayarli-d128-kisa/s2020 epoch_tren_ort_sn=0.8697 ∈ [0.01,16.0] |
| 🟢 OK | ikincil_aralik | bpr-ayarli-d256-kisa/s2020 epoch_tren_ort_sn=0.7229 ∈ [0.01,16.0] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli-d128-kisa/s2020 epoch_tren_ort_sn=7.898 ∈ [0.01,16.0] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli-d256-kisa/s2020 epoch_tren_ort_sn=12.8 ∈ [0.01,16.0] |
| 🟢 OK | ikincil_aralik | bpr-ayarli-d128-kisa/s2020 egitim_sure_sn=4.18 ∈ [0.01,180] |
| 🟢 OK | ikincil_aralik | bpr-ayarli-d256-kisa/s2020 egitim_sure_sn=3.23 ∈ [0.01,180] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli-d128-kisa/s2020 egitim_sure_sn=25 ∈ [0.01,180] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli-d256-kisa/s2020 egitim_sure_sn=39.75 ∈ [0.01,180] |
| 🟢 OK | ikincil_aralik | bpr-ayarli-d128-kisa/s2020 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | bpr-ayarli-d256-kisa/s2020 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli-d128-kisa/s2020 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli-d256-kisa/s2020 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | bpr-ayarli-d128-kisa/s2020 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | bpr-ayarli-d256-kisa/s2020 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli-d128-kisa/s2020 arama_seed=2019 ∈ [2019,2019] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli-d256-kisa/s2020 arama_seed=2019 ∈ [2019,2019] |
