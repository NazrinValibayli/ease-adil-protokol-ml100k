# lightgcn-varsayilan (kart: hipotezler/H03.md)

**Ebeveynden farkı (tek cümle):** `bpr-varsayilan` ile aynı `scripts/configs/varsayilan.yaml` (override yok), aynı seed/split; değişen tek şey `--model BPR` → `--model LightGCN` (RecBole 1.2.1 `properties/model/LightGCN.yaml` varsayılanları).

- Ebeveyn run'ları (K3, aynı seed eşleştirmesi): 20261010-000058_bpr-varsayilan_s2020, 20261010-000144_bpr-varsayilan_s2021, 20261010-000238_bpr-varsayilan_s2022, 20261010-000311_bpr-varsayilan_s2023, 20261010-000419_bpr-varsayilan_s2024
- Kod: rakip koduna/konfige dokunulmaz; koşucu `scripts/rakip_kos.py` (köprü). Ayrı `varyant_kos.py` yok.
- Koşum: kuyruk `tur1` (aşama 1 `lightgcn-varsayilan-kisa` s2020 epochs=3; aşama 2 s2020–2021; aşama 3 s2022–2024). Komut: `komut.txt`.
- Duman (foreground, 2026-10-10): runs/20261010-004506_fg-duman-lightgcn_s2020 — rc=0, valid R@10 0.1252 (3 epoch), kopru_tutarli=1, split_eslesti=1, n_param=168128, epoch 3.68 s eğitim + 0.29 s değerlendirme.
- **Köprü uyum katmanı (scipy):** RecBole 1.2.1 `LightGCN.get_norm_adj_mat` `dok_matrix._update` çağırır; env'deki scipy 1.17.1'de bu metod yok (ilk duman 20261010-004340 rc=1 AttributeError). `rakip_kos.py::scipy_dok_uyum` metodu scipy<=1.11 semantiğiyle (`dict.update` ≡ `self._dict.update`) yalnız eksikse ekler; LightGCN koşumlarının metrics.json'unda `uyum_yamasi: dok_matrix._update`. Eşdeğerlik: normalize komşuluk matrisi dok'suz bağımsız coo kurulumuyla karşılaştırıldı (seed 2020: nnz 161616 = 161616, desen aynı, max|fark| 1.5e-8). Regresyon: BPR s2020 epochs=20 (runs/20261010-004530_fg-kopru-bpr-varsayilan_s2020) K3 `20261009-235210_fg-onucus-bpr-varsayilan_s2020` ile metrics + per_user_valid.csv + preds_valid_top10.csv md5 bit-bit aynı.
- Eğri ölçümü: runs/20261010-004640_fg-egri-lightgcn_s2020 (epochs=12): MRR@10 epoch 0 0.2548 → epoch 1–5 düşer → epoch 6 0.2591'de geçer (stopping_step=10 penceresi içinde, erken bitme riski yok); epoch 11 R@10 0.157. 4.03 s/epoch.
