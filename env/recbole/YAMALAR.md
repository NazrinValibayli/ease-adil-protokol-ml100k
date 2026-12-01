# Rakip (RecBole 1.2.1) yamaları

RecBole kaynak dosyalarına (site-packages) **hiçbir değişiklik yapılmadı.**

## Köprüde (scripts/rakip_kos.py) çalışma-zamanı uyum katmanı — rakip koduna dokunmaz
| Tarih | Ad | Neden | Etki alanı | Eşdeğerlik kanıtı |
|---|---|---|---|---|
| 2026-10-10 | `scipy_dok_uyum()` | RecBole 1.2.1 LightGCN (`get_norm_adj_mat`) `scipy.sparse.dok_matrix._update` çağırıyor; scipy 1.17.1'de bu özel metot yok → LightGCN dumanı rc=1 (`runs/20261010-004340_fg-duman-lightgcn_s2020`, geçersiz) | Metot yalnız EKSİKSE, eski scipy'deki `dict.update` davranışıyla eklenir; kullanıldığı koşumun metrics.json'una `uyum_yamasi` yazılır | Normalize komşuluk matrisi dok'suz kurulan matrisle aynı (nnz 161616, maks. fark 1.5e-8); BPR s2020 epochs=20 koşumu K3 fg-onucus ile bit-bit aynı (metrics, per_user, preds md5) |
| 2026-10-10 | `atomik_json` yeniden deneme | Windows WinError 5 (progress.json yarışı) — bkz. gunluk arıza tablosu | Yalnız dosya yazımı | Metrik hesabına etki yok |
