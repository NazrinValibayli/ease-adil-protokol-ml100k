# ease-ayarli (kart: hipotezler/H11.md)

**Ebeveynden farkı (tek cümle):** `bpr-ayarli` ile aynı ayar prosedürü (v3 = v2 protokolü: TPE 20 deneme, n_startup 10, rstate 2019, seed-2019 split'i, valid R@10, sabır 25, arama tavanı 200 / doğrulama 300, `varsayilan.yaml` tabanı) ve aynı seed'ler; değişen tek şey model sınıfı `BPR` → `EASE` ve onun kendi aranan `reg_weight` değeri (uzay `ease.hyper`: loguniform [1, 1e4]).

- **Arama:** kuyruk `tur5-arama`, varyant `arama-ease`, s2019, 1 satır, sert sınır 60 dk.
  - Komut: `scripts/arama_kos.py --model EASE --hyper ease.hyper --protokol scripts/configs/arama/arama_protokolu-v3.json --deneme-siniri-dk 3 --deneme-asiminda dur --en-iyi-aralik 0.10 0.28`.
  - Kapılar (arama_kos rc): 5 = deneme > 3 dk → DUR; 6 = gerçekleşen ≠ 20; 7 = en iyi s2019 R@10 ∉ [0.10, 0.28]; 8 = `test_` anahtarı.
  - `kesik` bayrağı EASE'te tanımsızdır: epoch_sayisi=1 olduğu için hep false.
- **Doğrulama:** kuyruk `tur5` (aşama 1/2/3, beklenti `kuyruk/tur5.beklenti.json`). Arama bitince `kuyruk_uret.py tur5 --kuru` → `kuyruk_uret.py tur5` ile üretilir; arama rc=0 + en_iyi.json (duman değil, gerçekleşen 20) yoksa satır yazılmaz (rc=2).
  - Satır: `rakip_kos.py --model EASE --config varsayilan.yaml --seed <S> --params-json <arama-ease en_iyi.json> --set valid_metric=Recall@10 --set stopping_step=25 --set epochs=300`.
  - `--params-json`, kartın `--set reg_weight=<λ>` satırının JSON-tipli karşılığıdır (λ float olarak aynen geçer; YAML yuvarlaması yoktur). Ayrıca metrics.json'a `arama_deneme_sayisi`/`arama_seed`/`params_sha256` yazar (beklenti kuralları).
  - Çapraz referans `bpr-ayarli` × s2020–2024: tur3/tur4 komutuyla birebir aynı, bit-bit tekrar beklenir. Ebeveyn run'ları otomatik seçilir (tur4 çapraz ref 20261011-133344/134600/135808/141110/142537 = tur3 20261010-100413/… bit-bit aynı).
  - `secilen_konfig.json` üreteç tarafından arama run'ının en_iyi.json'undan kopyalanır.
- **Seçilen = varsayılan (λ=250.0 birebir) olursa:** `tur5` koşulmaz (rc=4); şef kararı gerekir. Sürekli uzayda bu olasılık pratikte sıfırdır.

## Foreground dumanlar (2026-10-12)
- 20261012-141309_fg-duman-ease-ayarli-kisa-l500_s2020: ayarlı override'lar + `reg_weight=500.0` (tek λ, arama değil; Steck 2019 ML-20M değeri). Sonuç: R@10 0.2386, NDCG 0.2568, MRR 0.4189. λ=250'den farklı → λ modele ulaşıyor (recbole_config.txt `reg_weight 500.0`).
- 20261012-141339_fg-arama-duman-ease_s2019: `--duman --max-evals 2`, v3 protokolü. 2/2 deneme rc=0, deneme başına 3.8–6.3 s, kopru_tutarli 1. d01 λ=5941 → 0.2186; d02 λ=309 → 0.2572. `sabit_override` = {Recall@10, 25, 200} protokolden okundu; protokol sha256 95a51a00…. Duman bütçeye sayılmaz (en_iyi.json `duman: true` → kuyruk_uret reddeder).
  - Not: TPE rstate deterministiktir; asıl aramanın ilk iki önerisi aynı olacaktır. Bu değerlerin görülmesi hiçbir seçimi değiştirmez.
