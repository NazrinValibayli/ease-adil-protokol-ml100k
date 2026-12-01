# Beklenti Kapısı — kuyruk `tur2` aşama 1 → **GEÇTİ**
*2026-10-10 07:46* · metrik `valid_recall@10` (max) · beklenti: `tur2.beklenti.json` · 3 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| bpr-varsayilan-r10-kisa | 1 | 0.0523 | 0.0523 | 12.0 |
| lightgcn-varsayilan-r10-kisa | 1 | 0.1252 | 0.1252 | 24.0 |
| neumf-varsayilan-r10-kisa | 1 | 0.1192 | 0.1192 | 25.1 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | aralik | bpr-varsayilan-r10-kisa: ort 0.0523 ∈ [0.0, 1.0] (Recall@10 metrik tanımı gereği [0,1]) |
| 🟢 OK | aralik | lightgcn-varsayilan-r10-kisa: ort 0.1252 ∈ [0.0, 1.0] (Recall@10 metrik tanımı gereği [0,1]) |
| 🟢 OK | aralik | neumf-varsayilan-r10-kisa: ort 0.1192 ∈ [0.0, 1.0] (Recall@10 metrik tanımı gereği [0,1]) |
| 🟢 OK | min_kosum | 3 başarılı koşum (en az 3) |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10-kisa/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10-kisa/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10-kisa/s2020 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10-kisa/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10-kisa/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10-kisa/s2020 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10-kisa/s2020 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10-kisa/s2020 n_param=1.681e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10-kisa/s2020 n_param=3.612e+05 ∈ [1,361153] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10-kisa/s2020 epoch_sayisi=3 ∈ [1,3] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10-kisa/s2020 epoch_sayisi=3 ∈ [1,3] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10-kisa/s2020 epoch_sayisi=3 ∈ [1,3] |
| 🟢 OK | ikincil_aralik | bpr-varsayilan-r10-kisa/s2020 egitim_sure_sn=1.85 ∈ [0.01,120] |
| 🟢 OK | ikincil_aralik | lightgcn-varsayilan-r10-kisa/s2020 egitim_sure_sn=13.42 ∈ [0.01,120] |
| 🟢 OK | ikincil_aralik | neumf-varsayilan-r10-kisa/s2020 egitim_sure_sn=10.14 ∈ [0.01,120] |
