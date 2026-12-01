# itemknn-varsayilan (kart: hipotezler/H01.md)

**Ebeveynden farkı (tek cümle):** `bpr-varsayilan` ile aynı `scripts/configs/varsayilan.yaml` (override yok), aynı seed/split; değişen tek şey `--model BPR` → `--model ItemKNN` (RecBole 1.2.1 `properties/model/ItemKNN.yaml` varsayılanları).

- Ebeveyn run'ları (K3, aynı seed eşleştirmesi): 20261010-000058_bpr-varsayilan_s2020, 20261010-000144_bpr-varsayilan_s2021, 20261010-000238_bpr-varsayilan_s2022, 20261010-000311_bpr-varsayilan_s2023, 20261010-000419_bpr-varsayilan_s2024
- Kod: rakip koduna/konfige dokunulmaz; koşucu `scripts/rakip_kos.py` (köprü). Ayrı `varyant_kos.py` yok.
- Koşum: kuyruk `tur1` (aşama 1 `itemknn-varsayilan-kisa` s2020 epochs=3; aşama 2 s2020–2021; aşama 3 s2022–2024). Komut: `komut.txt`.
- Duman (foreground, 2026-10-10): runs/20261010-004222_fg-duman-itemknn_s2020 — rc=0, valid R@10 0.2058, epoch_sayisi=1, best_epoch=0, kopru_tutarli=1, split_eslesti=1, n_param=1, egitim_sure_sn 2.4, koşum 33 s.
- Not: ItemKNN için TraditionalTrainer tek epoch koşar (`--set epochs` etkisiz); `n_param=1` (fake_loss). RecBole config'inde `train_neg_sample_args` uniform/1 görünür ve train loader 79 batch üretir (negatif örnekleme devre dışı DEĞİL, kartın uygulama notu bu noktada yanlış); fake_loss nedeniyle sonuca etkisi yok.
