# lightgcn-varsayilan-r10 (kart: hipotezler/H05.md)

**Ebeveynden farkı (tek cümle):** `lightgcn-varsayilan` ile aynı `varsayilan.yaml`, model (LightGCN) ve seed/split; değişen tek şey `--set valid_metric=Recall@10` (erken durdurma + en iyi epoch seçimi MRR@10 → Recall@10).

- Ebeveyn: `lightgcn-varsayilan`, seed 2020–2024 (eşleştirilmiş). Run_id'ler kuyruk üretiminde otomatik bulunur ve satırın `ebeveyn` alanına yazılır.
- Kod: ayrı `varyant_kos.py` yok; koşucu `scripts/rakip_kos.py` (köprü), rakip koduna/konfige dokunulmaz. Komut: `komut.txt`.
- Kuyruk `tur2` (`kos tur2 --kademeli`, beklenti `kuyruk/tur2.beklenti.json`): aşama 1 `lightgcn-varsayilan-r10-kisa` s2020 `--set epochs=3`; aşama 2 s2020–2021; aşama 3 s2022–2024. Satır zaman sınırı 50 dk; canlı kural tur1-v2 ile aynı.
- Satırlar elle yazılmaz: `PY scripts/kuyruk_uret.py tur2 --kuru` (plan + beklenti uyumu) → `PY scripts/kuyruk_uret.py tur2` (yazar). Ebeveyn run_id'leri üretim anında `runs/*/config.json + .done`'dan otomatik (varyant+seed, rc=0, en yeni); eksik varsa hiçbir satır yazılmaz (rc=2).
- Şef denetimi: metrics.json `"valid_metric": "Recall@10"` (metin alanı; Grep).
- κ ölçümü (Tur 3–4 maliyet kapısı): şef talimatı `--paralel 1` → tur2 seri koşar, κ ≈ 1 (paralel yük ölçülmez; tur2.beklenti `_kappa_olcumu` 2 slot varsayıyordu; şef kayda geçirmeli).
- **LightGCN erken durdurma notu (sonuclar/teshis-lightgcn-erken-durma.md):** varsayılan durdurma (MRR@10, stopping_step=10) LightGCN'i R@10 tepesinden çok önce kesiyor; erken durma kapalıyken eğri 218. epoch'ta hâlâ yükseliyordu (s2020 0.2278). Bu kolda valid_metric R@10'dur, ama `stopping_step=10` ve epoch tavanı protokolce SABİT (arama_protokolu.json → aranmayanlar; arama 200, doğrulama 300). R@10 platosu da 10 epoch'ta keser; tavana dayanan seed'ler ve aramada `kesik` bayrağı (epoch_sayisi=200 ve best_epoch≥190) raporlanır. Sabır/tavan değişikliği kart dışıdır: yalnız şef `arama_protokolu-v2.json`/yeni kartla.
- `scipy_dok_uyum` yaması otomatik (metrics.json `uyum_yamasi`). H10 `lightgcn-ayarli`'nın ebeveyni.
