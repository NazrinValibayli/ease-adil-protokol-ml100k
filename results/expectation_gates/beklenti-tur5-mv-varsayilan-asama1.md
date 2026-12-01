# Beklenti Kapısı — kuyruk `tur5-mv-varsayilan` aşama 1 → **GEÇTİ**
*2026-10-12 14:46* · metrik `valid_recall@10` (max) · beklenti: `tur5-mv-varsayilan.beklenti.json` · 1 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| multivae-varsayilan-kisa | 1 | 0.0457 | 0.0457 | 17.4 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | aralik | multivae-varsayilan-kisa: ort 0.0457 ∈ [0.0, 1.0] (Recall@10 metrik tanımı gereği [0,1]) |
| 🟢 OK | min_kosum | 1 başarılı koşum (en az 1) |
| 🟢 OK | ikincil_aralik | multivae-varsayilan-kisa/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | multivae-varsayilan-kisa/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | multivae-varsayilan-kisa/s2020 n_param=2.138e+06 ∈ [2137811,2137811] |
| 🟢 OK | ikincil_aralik | multivae-varsayilan-kisa/s2020 n_train_batch=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | multivae-varsayilan-kisa/s2020 epoch_sayisi=3 ∈ [1,3] |
| 🟢 OK | ikincil_aralik | multivae-varsayilan-kisa/s2020 egitim_sure_sn=4.45 ∈ [0.01,120] |
