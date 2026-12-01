# Beklenti Kapısı — kuyruk `k3-baseline-tekrar` aşama 3 → **GEÇTİ (uyarılı)**
*2026-10-10 00:07* · metrik `valid_recall@10` (max) · beklenti: `k3-baseline-tekrar.beklenti.json` · 2 koşum

| varyant | n | ort | seed değerleri | ort süre (s) |
|---|---|---|---|---|
| baseline | 2 | 0.2093 | 0.2005, 0.2181 | 47.1 |

## Kurallar
| seviye | kural | bulgu |
|---|---|---|
| 🟢 OK | sonlu | tüm değerler sonlu |
| 🟢 OK | farkli_seedler_farkli | baseline: seed'ler farklı |
| 🟢 OK | kollar_farkli | kollar birbirinden farklı |
| 🟡 UYARI | min_kosum | 2 başarılı koşum (en az 10) |
| 🟢 OK | aralik | baseline: ort 0.2093 ∈ [0.2019, 0.2345] (RecBole quick-start BPR ml-100k best-valid Recall@10 0.2195 (docs v1.2.1 general.rst @9a6f63d, test.yaml) ve 0.2169 (README v1.2.1) ± tolerans 0.015 (iki resmî koşum arası test farkı 0.0155; notlar/literatur-cipa.md §3 Seçenek A) — replikasyon kapısının YEŞİL aralığı) |
| 🟢 OK | ikincil_aralik | baseline/s2022 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline/s2023 split_eslesti=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline/s2022 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline/s2023 kopru_tutarli=1 ∈ [1,1] |
| 🟢 OK | ikincil_aralik | baseline/s2022 n_param=1.681e+05 ∈ [168128,168128] |
| 🟢 OK | ikincil_aralik | baseline/s2023 n_param=1.681e+05 ∈ [168128,168128] |
| 🟢 OK | ikincil_aralik | baseline/s2022 egitim_sure_sn=30.22 ∈ [1,1800] |
| 🟢 OK | ikincil_aralik | baseline/s2023 egitim_sure_sn=44.24 ∈ [1,1800] |
