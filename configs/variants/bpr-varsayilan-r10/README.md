# bpr-varsayilan-r10 (kart: hipotezler/H04.md)

**Ebeveynden farkı (tek cümle):** `bpr-varsayilan` ile aynı `varsayilan.yaml`, model (BPR) ve seed/split; değişen tek şey `--set valid_metric=Recall@10` (erken durdurma + en iyi epoch seçimi MRR@10 → Recall@10).

- Ebeveyn: `bpr-varsayilan`, seed 2020–2024 (eşleştirilmiş). Run_id'ler kuyruk üretiminde otomatik bulunur ve satırın `ebeveyn` alanına yazılır.
- Kod: ayrı `varyant_kos.py` yok; koşucu `scripts/rakip_kos.py` (köprü), rakip koduna/konfige dokunulmaz. Komut: `komut.txt`.
- Kuyruk `tur2` (`kos tur2 --kademeli`, beklenti `kuyruk/tur2.beklenti.json`): aşama 1 `bpr-varsayilan-r10-kisa` s2020 `--set epochs=3`; aşama 2 s2020–2021; aşama 3 s2022–2024. Satır zaman sınırı 30 dk; canlı kural tur1-v2 ile aynı.
- Satırlar elle yazılmaz: `PY scripts/kuyruk_uret.py tur2 --kuru` (plan + beklenti uyumu) → `PY scripts/kuyruk_uret.py tur2` (yazar). Ebeveyn run_id'leri üretim anında `runs/*/config.json + .done`'dan otomatik (varyant+seed, rc=0, en yeni); eksik varsa hiçbir satır yazılmaz (rc=2).
- Şef denetimi: metrics.json `"valid_metric": "Recall@10"` (metin alanı; Grep).
- Not: kart ebeveyn olarak K3 run'larını (20261010-000058… ) sayar; üreteç 'en yeni rc=0' kuralıyla tur1-v2 deterministik tekrarlarını seçebilir (aynı seed'de bit-bit aynı değer; ör. s2020 0.2085 = 0.2085). Aynı kuyrukta `bpr-varsayilan` referansı da yeniden koşulur.
- Bu kol H07 `bpr-ayarli`'nın ebeveynidir (H04 kararından bağımsız) ve tur3'te deterministik referans olarak tekrarlanır.
