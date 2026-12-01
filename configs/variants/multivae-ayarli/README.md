# multivae-ayarli (kart: hipotezler/H12.md)

> **Güncelleme (2026-10-12):** şef kararıyla H12 "ön-kayıtlı haliyle koşulur; sınırlılık beyanı".
> - `kuyruk/tur5-mv-arama.jsonl` (1 satır) YAZILDI.
> - `kuyruk/tur5-mv.beklenti.json` arama koşulmadan yazıldı.
> - `tur5-mv` doğrulama kuyruğu arama bitince `kuyruk_uret.py tur5-mv --kuru` → `tur5-mv` ile üretilecek.
> - Aşağıdaki "yazılmamış" ifadeleri bu karardan öncesine aittir.

**Ebeveynden farkı (tek cümle):** `bpr-ayarli` ile aynı ayar prosedürü (v3: TPE 20, n_startup 10, rstate 2019, s2019 split'i, valid R@10, sabır 25, tavan 200 / doğrulama 300) ve aynı seed'ler; değişen tek şey model sınıfı `BPR` → `MultiVAE` ve onun kendi aranan {learning_rate, dropout_prob, anneal_cap, mlp_hidden_size} değerleri (`multivae.hyper`; latent 128 → z=64 ve total_anneal_steps 200000 sabit).

- **Hazır ama yazılmamış:**
  - **Arama:** `kuyruk_uret.py tur5-mv-arama` → `arama_kos.py --model MultiVAE --hyper multivae.hyper --protokol .../arama_protokolu-v3.json --deneme-siniri-dk 70 --deneme-asiminda basarisiz --toplam-uyari-sa 9.0 --en-iyi-aralik 0.10 0.28`. Kuyruk sert sınırı 660 dk (kart: toplam > 11 sa → DUR).
  - **Doğrulama:** aramadan sonra `kuyruk_uret.py tur5-mv` → `rakip_kos.py --model MultiVAE --config varsayilan.yaml --seed <S> --params-json <arama-multivae en_iyi.json> --set valid_metric=Recall@10 --set stopping_step=25 --set epochs=300`, satır sınırı 30 dk. Çapraz referans bpr-ayarli × s2020–2024.
  - `--kuru --sahte-arama multivae=<sahte en_iyi.json>` ile sınandı: 11 satır, `mlp_hidden_size` liste olarak --params-json'da.
- **Neden yazılmadı:** duman öncül bulgusu (epoch başına 1 güncelleme; `anneal_cap` 0.02 ve 0.2 eşdeğer). Ayrıntı ve ölçümler `varyantlar/multivae-varsayilan/README.md` dosyasında.
- `kesik` sayımı: arama_kos v1 eşiğini kaydeder (epoch_sayisi=200 VE best_epoch ≥ 190). Kartın v2-tutarlı eşiği (≥ 175), `en_iyi.json` `deneme_listesi`ndeki epoch_sayisi/best_epoch alanlarından tahlilde hesaplanır; kod değişikliği gerekmez.
