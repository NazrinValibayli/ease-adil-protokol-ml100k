# ease-varsayilan (kart: hipotezler/H11.md, "Eşlik eden kol: varsayılan eksen")

**Ebeveynden farkı (tek cümle):** `bpr-varsayilan` ile aynı `scripts/configs/varsayilan.yaml` (override yok), aynı seed ve split; değişen tek şey `--model BPR` → `--model EASE` (RecBole 1.2.1 `properties/model/EASE.yaml`: `reg_weight 250.0`).

- **Ebeveyn run'ları** (aynı seed; kuyruk_uret.py en yeni rc=0 koşumu seçti, K3/tur1/tur2 ile bit-bit aynı): 20261010-074623 / 075931 / 080558 / 081127 / 082228 `_bpr-varsayilan_s2020…s2024`.
- **Kod:** rakip koduna ve konfige dokunulmaz. Koşucu `scripts/rakip_kos.py` (köprü). Ayrı `varyant_kos.py` yok, çünkü EASE stok RecBole yolu ve uyum yaması gerektirmiyor (`uyum_yamasi` alanı yazılmadı).
- **Kuyruk:** `tur5-varsayilan` (11 satır; beklenti `kuyruk/tur5-varsayilan.beklenti.json`).
  - aşama 1: `ease-varsayilan-kisa` s2020 (epochs=3, etkisiz);
  - aşama 2: ease-varsayilan + bpr-varsayilan, s2020–2021;
  - aşama 3: aynı iki kol, s2022–2024.
  - Satırlar `scripts/kuyruk_uret.py tur5-varsayilan` ile üretildi. Komut: `komut.txt`.
- **Protokol notu (H11):** EASE kapalı formludur: `get_trainer` TraditionalTrainer döndürür ve `epochs` 1'e zorlanır. Bu yüzden `valid_metric`, `stopping_step` ve `epochs` etkisizdir. Sonuç olarak `ease-varsayilan` ≡ `-r10` ≡ `-r10-s25`. Bu eşitlik duman koşumlarında bit-bit doğrulandı (aşağıda).

## Foreground dumanlar (2026-10-12, s2020; kosum.py ile damgalı)
| run | komut farkı | valid R@10 / NDCG@10 / MRR@10 | not |
|---|---|---|---|
| 20261012-141137_fg-duman-ease-varsayilan_s2020 | override yok | 0.2389 / 0.2563 / 0.4201 | epoch_sayisi 1, best_epoch 0, kopru_tutarli 1, split_eslesti 1, n_param 1, eğitim 1.6 s, toplam 41 s |
| 20261012-141235_fg-determinizm-ease-varsayilan_s2020 | aynı komut | aynı | per_user_valid.csv ve preds_valid_top10.csv sha256 aynı (514e6d89…, f39be0b5…) |
| 20261012-141248_fg-esdeger-ease-r10-s25-l250_s2020 | `valid_metric=Recall@10 stopping_step=25 epochs=300 reg_weight=250.0` | aynı | aynı sha256 → protokol override'ları etkisiz (H11 protokol notu) |

- `full_sort_predict` np.matrix → `torch.from_numpy(r.flatten())` (1×B·N) çıktısı RecBole'un `view(-1, n_items)` biçimiyle uyumlu. Bunun kanıtı: köprü (kullanıcı başına yeniden hesap) RecBole metrikleriyle eşleşti (`kopru_tutarli=1`).
- Train loader 79 yığın üretir (POINTWISE + uniform negatif). Sonuca etkisi yoktur, çünkü `calculate_loss` sabit 0 döndürür (ItemKNN ile aynı durum).
- s2020 bpr-varsayilan 0.2085'e göre +0.030. Kartın varsayılan kol beklentisi Δ_v ∈ [+0.005, +0.050] (merkez +0.027) ile uyumlu. Tek seed'dir, karar değildir.
