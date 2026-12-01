# K4 Yol Haritası — 8 tur taslağı (iki eksen)

*2026-10-10 · hipotez-tasarimcisi. Ön-kayıtlı kartlar: Tur 1 (H01–H03), Tur 2 (H04–H06), Tur 3 (H07–H09), Tur 4 (H10).
H04–H10 Tur 1 koşarken, hiçbir Tur 1 sonucuna bakılmadan yazıldı. Tur 1'e bağlı her kısım koşullu yazıldı ya da
"şef eklemesi" olarak beklenti dosyalarında formülle bırakıldı. Tur 5 ve sonrasındaki kart numaraları yer tutucudur.
Bir turun sonucu sonraki turun kapsamını değiştirebilir; bu durumda dosyaya bir "Revizyon" satırı eklenir.*

**Tez sorusu:** Varsayılan ayarlardaki model sıralaması, eşit bütçeli ayar yapıldıktan sonra da korunuyor mu?
**Sabitler:** RecBole 1.2.1 @9a6f63d. Veri ML-100K; bölme RS 8:1:1 RO user; tam sıralama. Seed 2020–2024: seed split'i de belirler,
aynı seed'deki bütün modeller aynı split'i kullanır, bu yüzden kıyaslar eşleştirilmiştir. Ana metrik valid Recall@10, ikincil NDCG@10.
Zorunlu kırılımlar: coverage@10, head-%20 payı, kuyruk-%80 isabeti, Q1 (en seyrek çeyrek) Hit@10. Hepsi
`scripts/hata_analizi.py --varyantlar ...` ile hesaplanır. Test kilitli.
**Gürültü tabanı:** İki BPR kolu arasındaki seed-düzeyi fark sd'si 0.0038. Bir kartın "kazanç" sayılması için Δ ≥ +0.008 ve
eşleştirilmiş t-testinde p < 0.05 gerekir (hata-analizi §4).

## Revizyonlar
- **Revizyon 1 (2026-10-10, Tur 2–4 kartları yazılırken; Tur 1 sonucuna bakılmadan):**
  (a) Tur 2 artık üç Z2 kartıdır: H04 BPR, H05 LightGCN, H06 NeuMF. Her ayarlı kartın tek-değişken ebeveyni,
  kendi modelinin "-r10" kolu olmak zorunda; bu yüzden H05/H06 Tur 1 kazananına bağlı değildir. ItemKNN için Z2 kartı
  yok (tek epoch; yapı gereği eşdeğer).
  (b) Eski taslaktaki "H06 ek model (NGCF/MultiVAE)" **düşürüldü**. Gerekçe: ayarlı eksende +1.3 sa ekler; ölçülen maliyetlerle
  bütçe zaten sınırda.
  (c) Ayarlı kart numaraları kaydı: H07 BPR, H08 ItemKNN, H09 NeuMF (Tur 3), H10 LightGCN (Tur 4). Eski taslakta LightGCN
  Tur 3'teydi; koordinatör planına uyularak Tur 4'e alındı.
  (d) Ayarlı eksen protokolü v1'den v2'ye geçti (aşağıda): `early_stop` devre dışı, `n_startup_jobs=10`, özel amaç fonksiyonu,
  ortak lr aralığı, arama epoch tavanı 200.
  (e) Tur 7 (protokol duyarlılığı) bütçe nedeniyle "yalnız tasarruf olursa" durumuna alındı (bütçe tablosu).
  (f) Durma sayacı Tur 5'ten itibaren işler (kullanıcı kararı 2026-10-10; eski "gerilim" bölümü kapandı).

## Tur planı

| Tur | Eksen | Kartlar | Aile | Amaç | Seri CPU-sa (merkez [aralık]) |
|---|---|---|---|---|---|
| **1** | Varsayılan | **H01 ItemKNN-v · H02 NeuMF-v · H03 LightGCN-v** (ebeveyn `bpr-varsayilan`, değişen tek şey model sınıfı) | A4 | Varsayılan tablonun 4 öğrenen kolu (Pop analitik referans) | ~1.5 (şef onayı 1.1–3.3) — KOŞUYOR |
| **2** | Varsayılan + protokol | **H04** `bpr-varsayilan-r10` · **H05** `lightgcn-varsayilan-r10` · **H06** `neumf-varsayilan-r10`. Her biri kendi varsayılanının üzerine `valid_metric: Recall@10` ekler (tek değişken) | A12 | Z2 seçim bedelini ölçmek. Ayarlı eksende seçim metriği etkisini ayar etkisinden **ayırmak** (Δ_toplam = Δ_Z2 + Δ_ayar). κ (paralel yavaşlama) ölçümü | 1.7 [1.1–2.5] |
| **3** | Ayarlı (I) | **H07** `bpr-ayarli` · **H08** `itemknn-ayarli` · **H09** `neumf-ayarli` (ebeveyn = kendi "-r10" kolu; değişen tek şey hp'lerin 20 TPE denemesiyle seçilmesi) | A1 | `baseline_tuned` (M3) ve iki rakibin ayarlı kolu | 3.5 [2.5–5.0] |
| **4** | Ayarlı (II) | **H10** `lightgcn-ayarli` (arama Tur 3 başında 2. slotta başlar) · **sıralama kararlılığı analizi** (kart değil; aşağıda ön-kayıtlı tahmin) | A1 / A12 | Ayarlı tabloyu tamamlamak. Tezin ana bulgusu bu turda çıkar | 5.3 [4.0–6.8] |
| 5 | Ayarlı kazanan | H11 negatif sayısı 1→4 · H12 embedding 64→128 · H13 kazananın tek yapısal düğmesi (LightGCN ise n_layers ±1; ItemKNN kazanırsa H13 yazılmaz) | A1 | Kazancın kaynağını ayrıştırmak | 1.2 |
| 6 | Adalet / birleşim | Ayna kartları (M3): TUT alan her ablasyon `bpr-ayarli`'ya da uygulanır. Birleşim kartı yalnız iki ablasyon tek başına TUT aldıysa | A1 | "Kazanç modele mi, düğmeye mi ait?" | 0.6 (yalnız Tur 5'te TUT varsa) |
| 7 | Protokol duyarlılığı | Z4 varyans ayrıştırması · TO duyarlılığı. **Her ikisi de KULLANICI ONAYI GEREKİR** | A12 | Makalenin protokol bulgusu bölümü | 1.0 — **yalnız Tur 2–4 tasarruf ederse** (Revizyon 1e) |
| 8 | Rezerv | Arıza tekrarları, eksik seed'ler, K5 hazırlığı | — | Bütçe tamponu | kalan |

## Ayarlı eksen protokolü v2 (Tur 3–4). KULLANICI ONAYI GEREKİR; 2026-10-10 kararı ve şef yetkisi kapsamında
Makine-okunur tanım: `scripts/configs/arama/arama_protokolu.json` + `bpr.hyper`, `itemknn.hyper`, `neumf.hyper`, `lightgcn.hyper`.
Bu tanım aramadan sonra değiştirilmez (değişiklik `-v2.json` olarak gerekçesiyle eklenir).

- **Bütçe:** model başına **gerçekleşen** 20 deneme (BPR dahil). hyperopt TPE, `algo = partial(tpe.suggest, n_startup_jobs=10)`,
  `rstate = default_rng(2019)`.
- **Üç tuzak ve önlemi** (kurulu paketlerde kaynak satırı okunarak doğrulandı):
  1. RecBole `HyperTuning(early_stop=10)` → `no_progress_loss(10)`: 10 ardışık denemede iyileşme olmazsa arama kesilir.
     Berling, Svahn & Said 2025 (doi:10.1145/3705328.3759321) RecBole 1.2.0'da aramaların 10–12 denemede kesildiğini gösterdi.
     **Önlem:** `early_stop_fn=None` (ya da ≥1000). Gerçekleşen deneme sayısı her modelde raporlanır ve beklenti kuralına
     (`arama_deneme_sayisi` = 20) girer.
  2. hyperopt `_default_n_startup_jobs = 20`: 20 denemede TPE hiç devreye girmez, arama fiilen rastgele olur.
     **Önlem:** `n_startup_jobs=10` (Optuna TPESampler varsayılanı).
  3. RecBole `quick_start.objective_function` test kümesini değerlendirir ve `ray.tune.report` çağırır (M4 ihlali).
     **Önlem:** özel amaç fonksiyonu kullanılır; her deneme test kilidi kapalı bir `rakip_kos.py` alt sürecidir.
- **Amaç:** `valid_metric: Recall@10` (erken durdurma + seçim). Arama **seed 2019** split'inde yapılır (split kaydı ve sızıntı
  denetimi önce; veri/protokol eki, onay 2026-10-10). Seçilen konfig 2020–2024'te 5 seed ile doğrulanır.
- **Epoch tavanı:** Aramada **200** (bütün modellerde eşit), doğrulamada 300 (ebeveynle aynı). Kesik denemeler bayraklanır.
  **Maliyet kapısı:** Tur 2 sonunda ve hiçbir deneme başlamadan önce κ ölçülür. Projeksiyon > 6.5 sa duvar ise tavan
  bütün modellerde 150'ye iner. `max_evals` hiçbir koşulda düşürülmez; LightGCN aramasına tek başına deneme kesintisi yapılmaz.
- **Arama uzayları** (kaynaklı ve ortak boyutlarda eşit aralıklı):

| Model | Boyut | Uzay | Varsayılan uzayda mı? | Kaynak |
|---|---|---|---|---|
| BPR | 2 | `learning_rate` loguniform[1e-4, 1e-2] × `weight_decay` ∈ {0, 1e-5, 1e-4, 1e-3} | ✔ (1e-3, 0) | RecBole ML-1M lr ızgarası {5e-5…7e-3} ortak aralığa kırpıldı. wd = LightGCN reg ızgarasının basamakları + 0; Rendle 2019/2020 |
| ItemKNN | 2 | `k` ∈ {10,50,100,200,250,300,400} × `shrink` ∈ {0,0.1,0.5,1,2} (35 nokta) | ✔ (100, 0) | RecBole ML-1M ızgarası birebir |
| NeuMF | 3 | `learning_rate` loguniform[1e-4, 1e-2] × `dropout_prob` ∈ {0,0.1,0.3} × `mlp_hidden_size` ∈ {[128,64],[64,32,16],[32,16,8]} | ✔ (1e-3, 0.1, [128,64]) | RecBole ML-1M ızgarası (lr'nin 5e-7…1e-5 noktaları dışarıda, **beyan edilir**). mlp: varsayılan / RecBole ML-1M / RecBole-GNN en iyisi |
| LightGCN | 3 | `learning_rate` loguniform[1e-4, 1e-2] × `n_layers` ∈ {1,2,3,4} × `reg_weight` ∈ {1e-5,1e-4,1e-3,1e-2} | ✔ (1e-3, 2, 1e-5) | RecBole ML-1M ızgarası (lr ortak aralığa genişletildi); LightGCN Tablo 3 |

  Ortak boyutlar: lr aralığı BPR, NeuMF ve LightGCN'de aynıdır; embedding hepsinde 64'te sabittir. Her modelde bir
  düzenlileştirme boyutu vardır, ama parametre modele özgüdür. Eşit olan deneme sayısıdır, CPU süresi eşit değildir:
  LightGCN araması BPR'ınkinin ~9 katı sürer. Bu fark makalede tablo olarak verilir.
- **Zamanlama (2 slot, torch iş parçacıkları değişmez):** Slot A'da H10 araması Tur 3 başında başlar, ardından H10 doğrulaması.
  Slot B'de sırayla: hat dumanı (1 ItemKNN + 1 BPR denemesi) → H08 → H07 → H09 aramaları → `tur3` doğrulama kuyruğu.
  Aramalar Tur 2 sonucundan bağımsızdır; doğrulamalar ise Tur 2 ebeveynlerini bekler.

## Tur 4 sıralama kararlılığı analizi: ön-kayıtlı tahmin (kart değil)
- **Ayarlı eksen R@10 sıralaması tahmini:** LightGCN ≥ BPR ≈ ItemKNN > NeuMF. Kaynaklar: RecBole-GNN ML-1M ayarlı (LightGCN 0.1861 >
  BPR 0.1776 > NeuMF 0.1651) ve Anelli 2022 Tablo 4 ML-1M ayarlı R@10 (BPRMF 0.166 > ItemKNN 0.163 > NeuMF 0.157).
- **Ayar kazancının büyüklük sırası tahmini:** NeuMF (Berling 2025 %+21) ≫ LightGCN ≈ BPR ≈ ItemKNN (Berling ItemKNN %+2.0,
  SGL %+2.7; RecBole-GNN BPR en iyi lr = varsayılan).
- **Koşullu (Tur 1 sonucuna göre):** Varsayılan eksende NeuMF BPR'ın önündeyse ayarlı eksende geride kalması beklenir.
  Bu, tezin "sıralama değişir" yönü olur (Rendle 2020, Anelli 2022). Varsayılan eksende LightGCN BPR'ın gerisindeyse,
  ayarlı eksende öne geçmesi beklenir (H03'ün n_layers=2/lr argümanı). Varsayılan sıralama tahminle zaten aynıysa
  Kendall τ = 1 beklenir ve tez bulgusu "sıralama korunuyor, aralar değişiyor" olur.
- Ölçüm: seed-eşleştirilmiş Kendall τ (varsayılan ve ayarlı sıralama, her seed'de ayrı; 5 τ değeri). Ayrıca "Z2'den arındırılmış
  varsayılan sıralama" (-r10 kolları) ile ayarlı sıralamanın τ'su hesaplanır. Bu ikinci τ, seçim metriğinin etkisini ayarın etkisinden ayırır.

## Tur 5 ablasyon çıpaları (literatur-cipa.md §5)
| Kart | Değişen tek şey | Beklenen Δ R@10 | Tavan | Kaynak |
|---|---|---|---|---|
| H11 | `train_neg_sample_args.sample_num` 1→4 | +0.000…+0.015 | > +0.03 | NCF'de en iyi oran 3–6; Rendle 2020'de m=8 (M2b) |
| H12 | `embedding_size` 64→128 | +0.000…+0.010 | > +0.03 | NCF Tablo 2 (azalan getiri); Rendle 2020 (M2a) |
| H13 | `n_layers` (ayarlı değer) ±1 | +0.000…+0.008 | > +0.02 | LightGCN Tablo 3, Gowalla 2→3 +0.0046 (M3d) |

## Bütçe özeti (Revizyon 1, ölçülmüş maliyetlerle; bütçe = makinenin duvar saati)
Ölçülmüş birim maliyetler (duman, i5-1035G1): BPR ~0.56 s/epoch (~50–60 s/koşum) · ItemKNN ~33 s/koşum · NeuMF 3.4 s/epoch
(2.18 s'si değerlendirme) · LightGCN 4.0 s/epoch (n_layers=2). Kalan K4 bütçesi ≈ 12 − Tur 1 (~1.5) ≈ **10 sa**.

| Kalem | Seri CPU-sa merkez [aralık] | Not |
|---|---|---|
| Tur 2 (H04 0.12 · H05 1.3 · H06 0.3) | 1.7 [1.1–2.5] | H05 baskın; κ ölçülür |
| Tur 3 arama (BPR 0.45 · ItemKNN 0.2 · NeuMF 2.1) | 2.75 [2.0–3.9] | epoch tavanı 200 |
| Tur 3 doğrulama (+ kuyruk-içi referans tekrarları) | 0.75 [0.5–1.1] | NeuMF'in seçilen lr'si düşükse üst uç |
| Tur 4 arama (LightGCN) | 4.0 [3.0–5.0] | en büyük kalem; kısa kesilmez |
| Tur 4 doğrulama (+ bpr-ayarli çapraz referans) | 1.3 [0.95–1.8] | |
| **Tur 2–4 toplam** | **10.5 [7.6–14.3] seri** | 2 slot, κ = 1.5 varsayımıyla (verim ×1.33) ≈ **7.9 sa duvar [5.7–10.7]** |
| Tur 5 | 1.2 seri ≈ 0.9 duvar | ayarlı kazanana ablasyon |
| Tur 8 rezerv | ≈ 1.2 | |
| Tur 6 / Tur 7 | 0.6 / 1.0 | yalnız tasarruf olursa (κ ≤ 1.3 ya da aramalar alt uçta biterse) |
| **Toplam** | | **≈ 10.0 sa duvar** (Tur 6–7 hariç) |

**Maliyet kapısı (ön-kayıtlı, yalnız maliyet ölçümüne dayanır):** Tur 2 sonunda (1) κ > 1.7 ya da Tur 3+4 projeksiyonu
> 6.5 sa duvar ise arama epoch tavanı bütün modellerde 150'ye iner; (2) yine > 7.5 sa ise Tur 5 tek karta iner, Tur 6–7
düşer ve K5'e Tur 4/5 sonrası geçilir. Tez sorusu Tur 4'te cevaplanır. Kullanıcı kararı gereği `max_evals=20` hiçbir
koşulda değişmez.
