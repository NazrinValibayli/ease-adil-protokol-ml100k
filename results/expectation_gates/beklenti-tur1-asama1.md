# Beklenti Kapısı — kuyruk `tur1` aşama 1 → **GEÇTİ**
*2026-10-10 00:53* · metrik `valid_recall@10` (max) · beklenti: `tur1.beklenti.json` · 3 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| itemknn-varsayilan-kisa | 1 | 0.2058 | 0.2058 | 14.0 |
| neumf-varsayilan-kisa | 1 | 0.1192 | 0.1192 | 24.8 |
| lightgcn-varsayilan-kisa | 1 | 0.1252 | 0.1252 | 22.4 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | aralik | itemknn-varsayilan-kisa: ort 0.2058 ∈ [0.0, 1.0] (Recall@10 metrik tanımı gereği [0,1]) |
| 🟢 OK | aralik | neumf-varsayilan-kisa: ort 0.1192 ∈ [0.0, 1.0] (Recall@10 metrik tanımı gereği [0,1]) |
| 🟢 OK | aralik | lightgcn-varsayilan-kisa: ort 0.1252 ∈ [0.0, 1.0] (Recall@10 metrik tanımı gereği [0,1]) |
| 🟢 OK | min_kosum | 3 başarılı koşum (en az 3) |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-kisa/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-kisa/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-kisa/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-kisa/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-kisa/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-kisa/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-kisa/s2020 n_param=1 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-kisa/s2020 n_param=3.612e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-kisa/s2020 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-kisa/s2020 epoch_sayisi=1 ∈ [1,3] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-kisa/s2020 epoch_sayisi=3 ∈ [1,3] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-kisa/s2020 epoch_sayisi=3 ∈ [1,3] |
| 🟢 OK | ikincil_aralik | itemknn-varsayilan-kisa/s2020 egitim_sure_sn=1.41 ∈ [0.01,120] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-kisa/s2020 egitim_sure_sn=10.49 ∈ [0.01,120] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-kisa/s2020 egitim_sure_sn=11.72 ∈ [0.01,120] |
