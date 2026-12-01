# Beklenti Kapısı — kuyruk `tur5-varsayilan` aşama 1 → **GEÇTİ**
*2026-10-12 14:26* · metrik `valid_recall@10` (max) · beklenti: `tur5-varsayilan.beklenti.json` · 1 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| ease-varsayilan-kisa | 1 | 0.2389 | 0.2389 | 14.6 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | aralik | ease-varsayilan-kisa: ort 0.2389 ∈ [0.0, 1.0] (Recall@10 metrik tanımı gereği [0,1]) |
| 🟢 OK | min_kosum | 1 başarılı koşum (en az 1) |
| 🟢 OK | ikincil_aralik | ease-varsayilan-kisa/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | ease-varsayilan-kisa/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | ease-varsayilan-kisa/s2020 n_param=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | ease-varsayilan-kisa/s2020 epoch_sayisi=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | ease-varsayilan-kisa/s2020 best_epoch=0 ∈ [0,0] |
| 🟢 OK | ikincil_aralik | ease-varsayilan-kisa/s2020 egitim_sure_sn=2.67 ∈ [0.01,120] |
