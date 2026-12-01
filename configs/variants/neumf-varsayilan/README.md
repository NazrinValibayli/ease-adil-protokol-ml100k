# neumf-varsayilan (kart: hipotezler/H02.md)

**Ebeveynden farkı (tek cümle):** `bpr-varsayilan` ile aynı `scripts/configs/varsayilan.yaml` (override yok), aynı seed/split; değişen tek şey `--model BPR` → `--model NeuMF` (RecBole 1.2.1 `properties/model/NeuMF.yaml` varsayılanları).

- Ebeveyn run'ları (K3, aynı seed eşleştirmesi): 20261010-000058_bpr-varsayilan_s2020, 20261010-000144_bpr-varsayilan_s2021, 20261010-000238_bpr-varsayilan_s2022, 20261010-000311_bpr-varsayilan_s2023, 20261010-000419_bpr-varsayilan_s2024
- Kod: rakip koduna/konfige dokunulmaz; koşucu `scripts/rakip_kos.py` (köprü). Ayrı `varyant_kos.py` yok.
- Koşum: kuyruk `tur1` (aşama 1 `neumf-varsayilan-kisa` s2020 epochs=3; aşama 2 s2020–2021; aşama 3 s2022–2024). Komut: `komut.txt`.
- Duman (foreground, 2026-10-10): runs/20261010-004308_fg-duman-neumf_s2020 — rc=0, valid R@10 0.1192 (3 epoch), kopru_tutarli=1, split_eslesti=1, n_param=361153, epoch 1.21 s eğitim + 2.18 s değerlendirme.
- Not: NeuMF'te `full_sort_predict` yok; köprü RecBole `_full_sort_batch_eval` → `predict` yolunu kullanır (kopru_tutarli=1 doğrulandı). Pointwise BCE, 1 negatif → 79 train batch/epoch.
