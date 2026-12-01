# Beklenti Kapısı — kuyruk `tur4-sabir` aşama 1 → **GEÇTİ**
*2026-10-10 10:53* · metrik `valid_recall@10` (max) · beklenti: `tur4-sabir.beklenti.json` · 3 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| bpr-varsayilan-r10-s25-kisa | 1 | 0.0523 | 0.0523 | 16.8 |
| lightgcn-varsayilan-r10-s25-kisa | 1 | 0.1252 | 0.1252 | 32.7 |
| neumf-varsayilan-r10-s25-kisa | 1 | 0.1192 | 0.1192 | 32.6 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | aralik | bpr-varsayilan-r10-s25-kisa: ort 0.0523 ∈ [0.0, 1.0] (metrik tanımı) |
| 🟢 OK | aralik | lightgcn-varsayilan-r10-s25-kisa: ort 0.1252 ∈ [0.0, 1.0] (metrik tanımı) |
| 🟢 OK | aralik | neumf-varsayilan-r10-s25-kisa: ort 0.1192 ∈ [0.0, 1.0] (metrik tanımı) |
| 🟢 OK | min_kosum | 3 başarılı koşum (en az 3) |
