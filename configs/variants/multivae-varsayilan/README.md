# multivae-varsayilan (kart: hipotezler/H12.md, "Eşlik eden kol: varsayılan eksen")

> **Güncelleme (2026-10-12):** şef kararıyla H12 "ön-kayıtlı haliyle koşulur; sınırlılık beyanı". `kuyruk/tur5-mv-varsayilan.jsonl` (11 satır) ve `.beklenti.json` YAZILDI; şef EASE zincirinden sonra başlatacak. Aşağıdaki "yazılmamış" ifadeleri bu karardan öncesine aittir.

**Ebeveynden farkı (tek cümle):** `bpr-varsayilan` ile aynı `varsayilan.yaml` (override yok: MRR@10, sabır 10, epochs 300, lr 1e-3), aynı seed ve split; değişen tek şey `--model BPR` → `--model MultiVAE` (RecBole 1.2.1 `MultiVAE.yaml`: mlp [600], latent 128, dropout 0.5, anneal_cap 0.2, total_anneal_steps 200000).

- **Kod:** stok RecBole, `scripts/rakip_kos.py`. `get_trainer` → `Trainer` (GENERAL). Uyum yaması yok.
- **Hazır ama YAZILMAMIŞ kuyruk:** `kuyruk_uret.py tur5-mv-varsayilan`, 11 satır: aşama 1 `multivae-varsayilan-kisa` s2020 epochs=3; aşama 2/3 multivae-varsayilan + bpr-varsayilan, satır sınırı 25 dk.
  - Canlı kural `K_TAM_MV`: `min_adim 100`, çünkü epoch başına 1 güncelleme var; 3 adımda R@10 0.046 ölçüldü.
  - Beklenti dosyası `kuyruk/tur5-mv-varsayilan.beklenti.json` henüz yok; üreteç beklentisiz Tur 5 kuyruğunu reddeder (rc=5).
- Komut: `komut.txt`.

## Duman + maliyet kapısı (2026-10-12, s2020, epochs=3, mlp [600])
| run | sonuç |
|---|---|
| 20261012-141416_fg-duman-multivae-varsayilan-kisa_s2020 | rc=0. R@10 0.0457 (epoch 0/1/2: 0.0223 / 0.0379 / 0.0457), kayıp 635.88 → 634.97 → 632.65 (sonlu). kopru_tutarli 1, split_eslesti 1, n_param 2,137,811, **n_train_batch 1**. Eğitim 1.06 (ısınma) / 0.18 / 0.20 s, değerlendirme 1.81 / 1.18 / 1.25 s |
| 20261012-141647_fg-determinizm-multivae-varsayilan-kisa_s2020 | aynı komut → kayıp dizisi ve per_user/top10 sha256 bit-bit aynı (ab70d0c4…, 138f2c09…) |
| 20261012-141703_fg-arama-duman-multivae_s2019 | `arama_kos --duman --max-evals 2 --epoch-tavani 3`, v3. 2/2 rc=0. `mlp_hidden_size` metni ('[200]', '[600,200]') listeye çözüldü ve recbole_config'e ulaştı. n_param [200] 713,811 · [600,200] 2,301,411. Eğitim 0.07–0.27 s/epoch, epoch başına toplam 0.76 s ([200]) / 1.59 s ([600,200]). `kesik=true` yalnız duman tavanı (3) yüzündendir |

**Ölçülen epoch süresi t** (eğitim + değerlendirme, mlp [600], ısınma dahil ortalama) = 0.48 + 1.41 ≈ **1.9 s**.
- Kart kapısı t > 15 s ya da P > 9 sa: **AŞILMADI**.
- Kart formülüyle P = 20 × 110 × 1.9 s ≈ 1.16 sa (arama) + doğrulama 5 × 300 × 1.9 s ≈ 0.79 sa → ≈ **1.95 sa**.
- En kötü durum (her deneme 200 epoch): 2.1 + 0.79 ≈ 2.9 sa; varsayılan kol ≤ 0.8 sa daha eklenir.
- Kart tahmini 9.6 sa [3.6–16] idi.

## ÖNCÜL BULGUSU (kartın duman maddesi "yığın sayısı/epoch (≈40)" TUTMADI)
- **Ölçülen:** `n_train_batch = 1`.
- **Neden (kaynak okundu):** RecBole 1.2.1 `recbole/data/utils.py` `get_dataloader` kayıt tablosu MultiVAE'yi `_get_AE_dataloader`'a bağlar. Bu fonksiyon train için `UserDataLoader` döndürür ve yığın başına `train_batch_size` = 2048 **kullanıcı** alır. 943 kullanıcı olduğundan epoch başına 1 yığın, yani 1 güncelleme yapılır.
- **Sonuçları (türetilmiş):**
  1. **Güncelleme sayısı:** 200 epoch = 200 güncelleme, 300 epoch = 300 güncelleme. Kart 200 epoch için ≈ 8000 varsaymıştı. BPR epoch başına 40 güncelleme yapar; MultiVAE'nin eksik eğitim riski yüksektir ve kesik > %50 sınırlılığı olasıdır.
  2. **β:** β = min(cap, u/200000), u ≤ 300 → β ≤ 0.0015. `anneal_cap` 0.02 (u = 4000'de bağlar) ve 0.2 **hiç bağlamaz**. İkisi aynı β yörüngesini, dolayısıyla bit-bit aynı eğitimi verir. Uzayın `anneal_cap` boyutu fiilen {0, >0} ikilisine iner. Kartın "0.02 ≈100. epochta bağlar; düğme etkin" öncülü bu kurulumda geçersizdir.
  3. **Maliyet:** kart tahmininin yaklaşık 1/4–1/5'i.
- **Durum:** kart kuralı (M1) gereği üst tablo değiştirilmedi. `arama-multivae`, `multivae-varsayilan` ve `multivae-ayarli` kuyruklara YAZILMADI.
- **Şef kararı:** (a) H12 olduğu gibi koşar; bulgu sınırlılık olarak beyan edilir. Ya da (b) koşumdan önce H12b açılır (ör. uzay ya da `total_anneal_steps` düzeltmesi; tasarımcı işi). Karar verildikten sonra yazılacak komutlar:
  - `kuyruk_uret.py tur5-mv-varsayilan` / `tur5-mv-arama`;
  - aramadan sonra `tur5-mv`;
  - beklenti dosyaları önceden yazılmalıdır.
