# Veri Manifesti — MovieLens-100K (8.1 / rec-1)

**İndirme ve denetim komutları** (Git Bash, WS kökünden; ikisi de tekrar çalıştırılabilir, toplam ≈1 dk):
```bash
PYTHONIOENCODING=utf-8 python -I -X utf8 scripts/veri_hazirla.py   # V1-V2 -> data/veri_hazirla.json
PYTHONIOENCODING=utf-8 python -I -X utf8 scripts/veri_denetim.py   # V3-V5 -> data/data_manifest.json, data/splits/
```
Tarih: 2026-10-09 · Hedef makine: yerel (Windows 10, i5-1035G1, CPU) · Ortam: `<venv>`
(Python 3.11.17, recbole 1.2.1, torch 2.5.1+cpu, numpy 1.26.4, pandas 2.2.3) · Ek paket kurulmadı.
Makinece okunur sayılar: `data/data_manifest.json`. Bu dosyadaki her sayı o JSON'dan gelir.

## Kaynak: RecBole ml-100k nereden okunuyor (önemli)
1. **RecBole'un kendi indiricisi ml-100k için ÇALIŞMIYOR.** `url.yaml` adresi
   `https://recbole.s3-accelerate.amazonaws.com/ProcessedDatasets/MovieLens/ml-100k.zip` →
   **HTTP 403 Forbidden** (2026-10-09 23:32:59; certifi ile TLS doğrulandıktan sonra, yani sertifika
   sorunu değil, erişim reddi).
2. **RecBole 1.2.1, `dataset == 'ml-100k'` olduğunda `data_path`'i yok sayıyor**
   (`recbole/config/configurator.py::_set_default_parameters`). `data_path=WS/data` verildiğinde
   çözülen yol `<venv>\Lib\site-packages\recbole\dataset_example\ml-100k` oldu
   (`override_yok_sayildi: true`). Yani `run_recbole(model=..., dataset='ml-100k')` koşumları
   **pip wheel'iyle gelen gömülü atomic dosyaları** okuyor. Bu dosyalar PyPI'dan programatik
   kurulumla geldi (`uv pip install recbole==1.2.1`, bkz. `env/KURULUM.md`).
3. Gömülü dosyalar üç ayrı yoldan doğrulandı (5/5 dosyada hepsi `true`):
   wheel `RECORD` sha256+boyut ↔ GitHub `RUCAIBox/RecBole@v1.2.1` raw dosyaları
   (`data/raw/recbole_github_v1.2.1/`) ↔ `data/ml-100k/` kopyası (aynı SHA256).
   İçerik eşdeğerliği orijinal GroupLens dosyasıyla da doğrulandı (aşağıda).
4. **Orijinal GroupLens** `ml-100k.zip` programatik olarak `data/raw/` altına indirildi, resmî
   `.md5` dosyasıyla doğrulandı ve zip-slip denetiminden sonra açıldı.

## Bütünlük
| Dosya | Bayt | Satır | SHA256 |
|---|---:|---:|---|
| ml-100k.inter (RecBole) | 1.979.230 | 100.001 (başlık + 100.000) | `4edb74e2a81178c2ba9ff381495f754f996c4aea351b1272ca36b43da0935eff` |
| ml-100k.user (RecBole) | 22.697 | 944 (başlık + 943) | `4f670007d9cfbeb9807e757209af1555b9bcc186bde25e767f67cb67c6dd5972` |
| ml-100k.item (RecBole) | 66.632 | 1.683 (başlık + 1.682) | `51d7cdf777ce5c0f5b32c1d947a4a81fe07d75e78abbe761e0cd4d0756064532` |
| ml-100k.kg (RecBole) | 3.515.608 | 91.632 | `200a0636fa07c218119a42e5bac7aa3e26e3665a6f919c1b22909bd412b14779` |
| ml-100k.link (RecBole) | 21.507 | 1.599 | `524dca2c3d62619688ab99b3ec53ea2acb9b64d38eafec3e02bdd0dc6bb7d948` |
| ml-100k.zip (GroupLens) | 4.924.029 | — | `50d2a982c66986937beb9ffb3aa76efe955bf3d5c6b761f4e3a7cd717c6a3229` |
| u.data (GroupLens) | 1.979.173 | 100.000 | `06416e597f82b7342361e41163890c81036900f418ad91315590814211dca490` |
| u.user (GroupLens) | 22.628 | 943 | `f120e114da2e8cf314fd28f99417c94ae9ddf1cb6db8ce0e4b5995d40e90e62c` |
| u.item (GroupLens) | 236.344 | 1.682 | `553841ebc7de3a0fd0d6b62a204ea30c1e651aacfb2814c7a6584ac52f2c5701` |

- GroupLens zip **MD5 resmî = ölçülen = `0e33842e24a9c977be4e0107933c0723`** (eşleşti). Zip 24 girdi içeriyor.
  Diğer 19 dosyanın (README, u1–u5/ua/ub base/test vb.) hash'leri `data_manifest.json` içinde.
- `data/` toplam: 43 dosya, 38 MB (`ml-100k/` 5 dosya 5,4 MB · `raw/` 30 dosya 26 MB · `splits/` 6 dosya 6,8 MB).
- **RecBole ↔ GroupLens tutarlılığı:** `.inter` ile `u.data` (user,item,rating,timestamp) dörtlü
  kümeleri **birebir eşit** (100.000 = 100.000); kullanıcı 943 = 943, öğe 1.682 = 1.682; `.user` ile
  `u.user` 5'li demografik kayıtları eşit; `.item` ve `u.item` id kümeleri eşit. `u.info`: "943 users,
  1682 items, 100000 ratings".
- **"944 kullanıcı" açıklaması (doğrulandı):** RecBole `dataset.user_num = 944`, `item_num = 1683`;
  `id2token(user_id, 0) = '[PAD]'`, `id2token(item_id, 0) = '[PAD]'`. Gerçek kullanıcı 943, öğe 1.682.
  (Ayrıca `ml-100k.user` 944 satırdır: başlık + 943.) Katalogdaki "944", PAD dahil sayımdır.

## Varsayılan config (override yok, yalnız `data_path`, ml-100k için zaten yok sayılıyor)
`Config(model='BPR', dataset='ml-100k')` → `init_seed(2020, True)` → `create_dataset` → `data_preparation`
(`run_recbole` ile aynı sıra).
- `eval_args`: `split={'RS':[0.8,0.1,0.1]}`, `order=RO`, `group_by=user`, `mode={valid: full, test: full}`
- `seed=2020`, `reproducibility=True`, `metrics=[Recall,MRR,NDCG,Hit,Precision]`, `topk=[10]`,
  **`valid_metric=MRR@10`** (konu.md'deki ana metrik Recall@10'dan farklı; aşağıdaki Belirsizlikler'e bakın)
- `load_col={inter:[user_id,item_id,rating,timestamp]}`. `.user/.item/.kg/.link` yüklenmiyor.
- Filtreleme yok: `rm_dup_inter=None`, `val_interval=None`, `threshold=None`,
  `user/item_inter_num_interval=None`. Sonuç olarak **filtre sonrası = filtre öncesi: 943 kullanıcı,
  1.682 öğe, 100.000 etkileşim**. Rating eşiği yok: 1–2 yıldızlı 17.480 puan (6.110 + 11.370) dahil,
  **tüm puanlar pozitif örtük geri bildirim** sayılıyor.
- `normalize_all=True`: timestamp min-max ile [0,1]'e çekiliyor (bkz. Sızıntı/TO notu).

## Split
| Bölüm | Etkileşim | Oran | Kullanıcı | Öğe | Train'de olmayan öğe etkileşimi | Kaynak |
|---|---:|---:|---:|---:|---:|---|
| train | 80.808 | 0,8081 | 943 | 1.655 | — | RecBole RS 8:1:1, RO, user-grouped, seed=2020 |
| valid | 9.596 | 0,0960 | 943 | 1.236 | 12 | aynı |
| test | 9.596 | 0,0960 | 943 | 1.246 | 21 | aynı |

- Oranların tam 0,8/0,1/0,1 olmamasının nedeni: kullanıcı bazında `int(0.1·n)` aşağı yuvarlanıyor ve
  kalan train'e ekleniyor (`_calcu_split_ids`). Her kullanıcının valid ve test'te en az 2 etkileşimi
  var (min 20 → 2).
- Resmî bir val kümesi yok. RecBole split'i train/valid/test'i aynı anda üretiyor ve test'e yalnızca
  sayım için bakıldı. GroupLens'in u1–u5/ua/ub hazır bölmeleri **kullanılmıyor** (RecBole protokolü esas alındı).
- **Kayıt (V3):** `data/splits/ml-100k_RS811_RO_user_seed{2020..2024}.json` ve
  `ml-100k_RS811_TO_user.json`. Her dosyada (user_token, item_token) listeleri ve bölüm başına
  `parmak_izi` (sıralı çiftlerin sha256'sı) var. seed2020: train `7faaa43c…`, valid `2ddc1231…`,
  test `e7f3f1e7…`. RecBole split'i her koşumda kendi içinde yeniden üretiyor. Koşumlar
  `scripts/veri_denetim.py::parmak_izi(dataset, train, valid, test)` ile kayıtlı parmak iziyle
  eşitliği assert etmeli.

### Seed → split bağımlılığı (ölçüm)
- **Aynı seed, aynı split:** seed 2020 ile süreç içinde iki kez ve ayrı süreçlerde üç kez koşuldu.
  Parmak izleri ve split dosyalarının SHA256'ları birebir aynı çıktı.
- **Seed değişince split de DEĞİŞİYOR.** `build()` içindeki `torch.randperm` karıştırması
  `init_seed(config.seed)` sonrasında çalışıyor. seed 2020'ye göre test Jaccard değerleri:
  2021 0,0525 · 2022 0,0514 · 2023 0,0513 · 2024 0,0524. 5 seed'in tüm çiftleri arasında Jaccard
  min 0,0499 · max 0,0525 · ortalama 0,0512. Bu değer, bağımsız rastgele %10 seçiminin beklenen
  Jaccard'ı olan ≈0,0526 (0,01/0,19) ile uyumlu, yani split'ler fiilen bağımsız. Train Jaccard ≈0,678.
  Bölüm boyutları her seed'de aynı: 80.808/9.596/9.596.
- **Split modelden bağımsız:** seed 2020'de BPR, LightGCN, ItemKNN ve NeuMF ile parmak izleri aynı.
  İki eksenli karşılaştırmada modeller aynı seed'de aynı split'i görüyor.
- **Sonuç (karar şefin):** `run_recbole(..., config_dict={'seed': s})` ile yapılan 5 seed'lik bir
  protokolde varyans **split + başlatma** varyansını birlikte içerir. Split'i sabit tutmak istenirse
  özel bir koşucu gerekir (split için seed=2020, `data_preparation` sonrasında model init için ayrı
  seed). TO bölmesi seed'den bağımsız (aşağıda).

## Dağılım (filtre sonrası = tüm veri)
- Kullanıcı 943 · öğe 1.682 · etkileşim 100.000. **Yoğunluk 0,063047 · seyreklik %93,6953** (gerçek
  sayılarla). RecBole'un PAD dahil seyreklik değeri 0,937058'dir (doküman log'undaki %93,7058).
- Kullanıcı başına etkileşim: min 20 · p25 33 · **medyan 65** · ortalama 106,04 · p75 148 · max 737
  (Gini 0,4719).
- Öğe popülerliği: min 1 · p25 6 · **medyan 27** · ortalama 59,45 · p75 80 · max 583 (Gini 0,629).
- Uzun kuyruk: 1 etkileşimli öğe 141 · <5 olan 333 · <10 olan 530 · <20 olan 743 (öğelerin %44'ü).
  En popüler %1 öğe etkileşimlerin %7,63'ünü, %10'u %42,7'sini, %20'si %64,62'sini alıyor.
  Etkileşimlerin %50'si 215 öğede, %80'i 536 öğede toplanıyor.
- Rating dağılımı: 1★ 6.110 · 2★ 11.370 · 3★ 27.145 · 4★ 34.174 · 5★ 21.201.
- Tarih aralığı (UTC): 1997-09-20 03:05:10 – 1998-04-22 23:10:38.

## Sızıntı denetimi
**(user,item) çift çakışması: train∩valid 0 · train∩test 0 · valid∩test 0 · üçlü 0** (RO seed 2020,
TO-user ve TO-global için de 0). **Tekrarlı (user,item) çifti: 0** (ham veride).

Bölme türü: **rastgele sıralı (RO), kullanıcıya göre gruplanmış 8:1:1 holdout, full ranking**.
Leave-one-out veya zamansal bölme değil.

| Ölçüt (test, kullanıcı içi) | RO seed 2020 (varsayılan) | TO, kullanıcıya göre 8:1:1 | TO, global 8:1:1 |
|---|---:|---:|---:|
| Kullanıcının son train etkileşiminden **önce** olan test etkileşimi | **9.364 / 9.596 (%97,58)** | 2 / 9.596 (%0,02) | 0 / 10.000 |
| Etkilenen kullanıcı | 939 / 943 | 1 | 0 |
| Kullanıcının ilk test etkileşiminden **sonra** olan train etkileşimi | 72.965 / 80.808 (%90,29) | 3 (≈%0,00) | 0 |
| Valid için "önce" oranı | %97,46 (9.352) | %0,05 (5) | 0 |
| Global son train zamanından önce olan test | %99,98 (9.594) | %99,98 (9.594) | 0 |
| Train'de olmayan test kullanıcısı | 0 | 0 | 97 / 166 |
| Train'de olmayan öğeye ait test etkileşimi | 21 | 46 | 149 |

- RO'da "önce" oranı seed'e karşı kararlı: 2020–2024 için %97,58 · %97,72 · %97,79 · %97,80 · %97,77.
- **Varsayılan protokol zamansal olarak sızdırıyor:** test etkileşimlerinin %97,6'sı aynı
  kullanıcının train geçmişinin içine düşüyor (alan-protokolleri §08'deki "random split gelecekten
  öğrenir" tuzağı). Bu, ML-100K + RecBole quick-start'ın bilinen ve literatürde de paylaşılan bir
  özelliği. Makalede açıkça yazılmalı ve TO kullanıcıya göre bölme ile duyarlılık analizi önerilir
  (seed 2020'de TO ile RO arasındaki test Jaccard değeri 0,0509).
- **TO-user'daki 2 artık vaka bir RecBole yan etkisi:** `normalize_all=True` timestamp'i [0,1]'e
  çekiyor ve `build()` bunu float32'ye çeviriyor. Bu dönüşümde 49.282 tekil ham zaman damgası
  49.118'e iniyor. 1 saniye arayla atılmış iki puan (kullanıcı 444: 891979402 ve 891979403) çakışıyor
  ve kararlı sıralama dosya sırasına düşüyor. Ayrıca aynı saniyede verilmiş 50.561 "fazladan"
  etkileşim var (943 kullanıcının hepsinde). TO-user'da 141 test etkileşimi, kullanıcının son train
  etkileşimiyle aynı saniyede.
- TO-global'in kullanıcılar arası sızıntısı yok (train sonu 1998-03-07 02:21, test başı
  1998-03-31 22:11 UTC). Ancak 166 test kullanıcısının 97'si train'de hiç görünmüyor (soğuk
  başlangıç). Bu yüzden full-ranking CF için ana protokol olarak uygun değil, yalnızca bilgi amaçlı.
- TO-user, kullanıcı içi zaman sızıntısını gideriyor ama kullanıcılar arası sızıntıyı gidermiyor
  (test'in %99,98'i global son train zamanından önce).

## Lisans ve etik
GroupLens `README` ("SUMMARY & USAGE LICENSE") başlığından doğrulandı:
- Yalnızca **araştırma amaçlı** kullanılabilir. **Ticari veya gelir getirici kullanım** için GroupLens
  öğretim üyesinden önceden izin gerekir.
- **Ayrı izin olmadan yeniden dağıtılamaz.** Bu yüzden `data/` git'e girmiyor (`WS/.gitignore` içinde
  `data/` var). Makale veya kod paylaşımında veri değil, indirme betiği verilecek.
- Minnesota Üniversitesi veya GroupLens'in onayı ima edilemez.
- **Atıf zorunlu:** F. Maxwell Harper ve Joseph A. Konstan. 2015. *The MovieLens Datasets: History and
  Context.* ACM TiiS 5(4), Article 19. DOI 10.1145/2827872.
- RecBole (MIT lisansı) ml-100k'yı wheel içinde yeniden dağıtıyor. Bizim kullanımımız araştırma
  amaçlı olduğu için GroupLens koşullarına uyuyor. RecBole'a da atıf yapılmalı (Zhao ve ark.).
- Kişisel veri: kullanıcılar anonim sayısal id'lerle temsil ediliyor. `.user` dosyasındaki
  yaş/cinsiyet/meslek/posta kodu varsayılan config'te **yüklenmiyor** ve kullanılmıyor.

## Literatürle uyum
| Kaynak | Değer | Bizim ölçüm | Uyum |
|---|---|---|---|
| konu.md / katalog | "944 kullanıcı, 100K etkileşim" | 943 gerçek + [PAD] = `user_num` 944; 100.000 | Uyumlu (PAD dahil sayım) |
| GroupLens README / u.info | 943 kullanıcı, 1.682 film, 100.000 puan; kullanıcı başına ≥20 | 943 / 1.682 / 100.000; min 20 | Uyumlu |
| GroupLens README | 19 Eyl 1997 – 22 Nis 1998 | 1997-09-20 03:05 UTC – 1998-04-22 23:10 UTC | Uyumlu (ilk kayıt ABD saatiyle 19 Eylül akşamı) |
| RecBole quick-start dokümanı | 944 kullanıcı, 1.683 öğe, 100.000 etkileşim, seyreklik %93,70575; eval_args RS 8:1:1, RO, user, full | 944 / 1.683 / 100.000 / 0,937058; aynı eval_args | Uyumlu. Dokümanda seed yazmıyor (varsayılan 2020 varsayılır) |

BPR çıpasının (Recall@10 0,2523 / NDCG@10 0,292) bu split ile yeniden üretilmesi K3'ün işi.

## Belirsizlikler
1. **Veri kaynağı istisnası (V1):** RecBole indiricisi (S3 403) çalışmadığı ve 1.2.1 ml-100k için
   `data_path`'i yok saydığı için deneyler gömülü paket dosyalarını okuyor. Bu dosyalar programatik
   olarak geldi (PyPI wheel) ve wheel RECORD, GitHub v1.2.1 etiketi ve GroupLens içeriğiyle doğrulandı.
   `data/ml-100k/` aynı SHA256'lı bir arşiv kopyası. Deneylerin bu kopyayı okuması istenirse farklı
   bir veri seti adı kullanılmalı (ör. `ml-100k-ws`).
2. **`valid_metric=MRR@10` (RecBole varsayılanı):** erken durdurma ve en iyi model seçimi MRR@10 ile
   yapılıyor, ana metrik ise Recall@10. Varsayılan eksen bu haliyle mi kalacak, ayarlı eksende
   seçim Recall@10'a mı çekilecek? Bu protokol kararı şefe ait.
3. **Seed → split bağımlılığı:** çoklu seed protokolünde split'in sabit mi değişken mi olacağı
   şefin kararı (ölçüm yukarıda).
4. Rating eşiği yok, 1–2★ puanlar da pozitif sayılıyor. Bu RecBole varsayılanı ve literatürdeki
   ML-100K çıpasıyla uyumlu ama makalede açıkça yazılmalı.
5. TO duyarlılık analizindeki float32 timestamp çakışması (164 tekil damga kaybı) etkisi küçük
   (2 test vakası) ama raporlanmalı.
