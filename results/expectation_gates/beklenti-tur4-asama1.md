# Beklenti Kapısı — kuyruk `tur4` aşama 1 → **GEÇTİ**
*2026-10-11 13:19* · metrik `valid_recall@10` (max) · beklenti: `tur4.beklenti.json` · 1 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| lightgcn-ayarli-kisa | 1 | 0.1259 | 0.1259 | 45.5 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | aralik | lightgcn-ayarli-kisa: ort 0.1259 ∈ [0.0, 1.0] (Recall@10 metrik tanımı gereği [0,1]) |
| 🟢 OK | min_kosum | 1 başarılı koşum (en az 1) |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli-kisa/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli-kisa/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli-kisa/s2020 n_param=1.681e+05 ∈ [168128,168128] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli-kisa/s2020 epoch_sayisi=3 ∈ [1,3] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli-kisa/s2020 egitim_sure_sn=12.07 ∈ [0.01,120] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli-kisa/s2020 arama_deneme_sayisi=20 ∈ [20,20] |
| 🟢 OK | ikincil_aralik | lightgcn-ayarli-kisa/s2020 arama_seed=2019 ∈ [2019,2019] |
