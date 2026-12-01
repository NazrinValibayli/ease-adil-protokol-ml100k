# Beklenti Kapısı — kuyruk `tur5-mv` aşama 1 → **GEÇTİ**
*2026-10-13 00:01* · metrik `valid_recall@10` (max) · beklenti: `tur5-mv.beklenti.json` · 1 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| multivae-ayarli-kisa | 1 | 0.0447 | 0.0447 | 22.7 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | aralik | multivae-ayarli-kisa: ort 0.0447 ∈ [0.0, 1.0] (Recall@10 metrik tanımı gereği [0,1]) |
| 🟢 OK | min_kosum | 1 başarılı koşum (en az 1) |
| 🟢 OK | ikincil_aralik | multivae-ayarli-kisa/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | multivae-ayarli-kisa/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | multivae-ayarli-kisa/s2020 n_param=2.138e+06 ∈ [713811,2301411] |
| 🟢 OK | ikincil_aralik | multivae-ayarli-kisa/s2020 n_train_batch=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | multivae-ayarli-kisa/s2020 epoch_sayisi=3 ∈ [1,3] |
| 🟢 OK | ikincil_aralik | multivae-ayarli-kisa/s2020 egitim_sure_sn=2.66 ∈ [0.01,120] |
| 🟢 OK | ikincil_aralik | multivae-ayarli-kisa/s2020 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | multivae-ayarli-kisa/s2020 arama_seed=2019 ∈ [2019,2019] |
