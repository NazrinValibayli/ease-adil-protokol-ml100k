# Adil Ayar Bütçesi Altında Model Sıralaması: ML-100K'da EASE<sup>R</sup>, Ayarlı BPR ve LightGCN'in Ön-Kayıtlı Karşılaştırması

[![Kod lisansı: MIT](https://img.shields.io/badge/kod-MIT-blue.svg)](LICENSE)
[![Kayıt lisansı: CC BY 4.0](https://img.shields.io/badge/kay%C4%B1tlar-CC%20BY%204.0-lightgrey.svg)](#lisans)
[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](env/README.md)
[![RecBole 1.2.1](https://img.shields.io/badge/RecBole-1.2.1-orange.svg)](configs/README.md)

Aşağıdaki çalışmanın eksiksiz deney kodu, ön-kayıtlı hipotez kartları, arama yapılandırmaları, analiz betikleri ve deney kayıtları:

> **Adil Ayar Bütçesi Altında Model Sıralaması: ML-100K'da EASE<sup>R</sup>, Ayarlı BPR ve LightGCN'in Ön-Kayıtlı Karşılaştırması**  
> **Yazar:** Nazrin VALIBAYLI (`250801904@ostimteknik.edu.tr`) · **Danışman:** Ufuk ASIL — OSTİM Teknik Üniversitesi, Ankara, Türkiye

![Altı modelin varsayılan ve ayarlı eksen Recall@10 dağılımları](figures/sekil1_varsayilan_vs_ayarli.png)

*Makalenin 2. Şekli. Altı öneri modelinin ML-100K doğrulama bölümündeki Recall@10 dağılımları (5 eşleştirilmiş tohum: 2020–2024): (a) saf RecBole 1.2.1 varsayılanları (MRR@10 seçimi, sabır = 10), (b) BPR dahil her modele 20 denemelik TPE bütçesi veren ayarlı eksen (Recall@10 seçimi, sabır = 25). Kırmızı halkalar erken platoda (en iyi epoch < 30) durdurulan tohumları, dikey kesikli çizgi rakip BPR ortalamasını gösterir.*

---

## Çalışmanın özeti

Öneri modeli karşılaştırmalarında klasik tabanlar çoğu kez çerçeve varsayılanlarıyla koşulur; önerilen modelin üstünlüğü bu asimetriden doğabilir. Bu çalışmada MovieLens-100K (ML-100K) üzerinde RecBole 1.2.1 ile altı modeli (**BPR, ItemKNN, NeuMF, LightGCN, MultiVAE, EASE<sup>R</sup>**) ve popülerlik referansını (**Pop**), **BPR dahil her modele eşit 20 denemelik TPE ayar bütçesi** veren, ön-kayıtlı ve test kilitli iki eksenli bir protokolde beş eşleştirilmiş tohumla karşılaştırdık:

- **EASE<sup>R</sup> eşit bütçede açık ara lider.** Kapalı formlu doğrusal öğe-öğe modeli **EASE<sup>R</sup>**, rakip ayarlı BPR'ı doğrulama Recall@10'da **+0.0113** (*p*<sub>Holm</sub> = 0.021, 30 testlik birincil aile), test Recall@10'da **+0.0204** (%95 GA [+0.0165, +0.0243], **+%7.9 göreli artış**, 5/5 tohum) ve test NDCG@10'da **+0.0299** farkla geçer. Ayarlı LightGCN'e karşı test farkı **+0.0210**'dur (keşifsel). Üstelik 20 denemelik arama EASE<sup>R</sup>'da **97 sn**, BPR'da **1.359 sn** (14× hızlı) sürer.
- **Varsayılan sıralama erken durdurma tuzağıdır.** Saf varsayılan eksende LightGCN en sonda görünür (0.1910 vs BPR 0.2119), ancak hiçbir fark anlamlı değildir (*p*<sub>Holm</sub> = 1.00). Açık modelden değil, sabır = 10 kuralının iki tohumu (2020 ve 2023) henüz 14. ve 18. epoch'ta geçici bir platoda kesmesinden kaynaklanır.
- **Eşit ayarda LightGCN ile BPR eşdeğerdir.** Sabır 10 → 25 adımı LightGCN'i 5/5 tohumda **+0.0455** yükseltir. Eşit bütçeli ayar ve sabır 25 altında LightGCN ile BPR Recall@10'da **±0.008 sınırında istatistiksel olarak eşdeğerdir** (doğrulama TOST *p* = 0.0016; test farkı −0.0006, TOST *p* = 0.0003).
- **Kapasite denetimi (H14) farkı kapatmaz.** Ayarlı BPR ve LightGCN'in gömme boyutunu 64'ten 128 ve 256'ya (4× parametre) çıkarmak ayırt edilebilir bir kazanç getirmez (*p* > 0.12); EASE<sup>R</sup> marjı dört kolda da korunur (+0.0080 ile +0.0094, *p* < 0.01).
- **Dürüst çeşitlilik ödünleşimi.** EASE<sup>R</sup>'ın doğruluk üstünlüğü baş-%20 popüler öğelerde yoğunlaşır (+0.0286, 5/5); katalog kapsaması ayarlı BPR'a göre 0.313'ten **0.209**'a iner (−0.104, 0/5) ve kuyruk-%80 isabeti daha düşüktür (−0.0145).

---

## Problemin ve bulguların görsel kanıtları

### LightGCN neden varsayılan eksende sonuncu göründü?

![LightGCN erken durdurma platosu](figures/sekil2_lightgcn_plato.png)

*Erken durdurma kapatıldığında (sabır = 300) LightGCN tohum 2020 ve 2021 doğrulama Recall@10 eğrileri. Varsayılan kural (MRR@10, sabır = 10) tohum 2020'yi 14. epoch'ta (0.1626) keserken, eğitim sürdürüldüğünde model aynı tohumdaki varsayılan BPR'ı (0.2085) aşarak 0.2278'e ulaşır.*

### Sabır duyarlılığı: LightGCN ile BPR/NeuMF ayrışması

![Sabır duyarlılığı](figures/sekil3_sabir_duyarliligi.png)

*RecBole erken durdurma kuralının sabır 25 eğrileri üzerinde p = 1…25 için yeniden oynatılması (5 tohum ort. ± std). BPR ve NeuMF yaklaşık p = 10–16 sonrasında yataylaşırken LightGCN sabır arttıkça tırmanır ve BPR'ı ancak p ≥ 15 sonrasında geçer.*

### Ayarlı eksen test sıralaması ve kapasite denetimi (H14)

![Test sıralaması ve H14 kapasite denetimi](figures/sekil4_test_ve_kapasite.png)

*(a) Kilitli test bölümünde ayarlı eksen Recall@10 sıralaması (5 tohum ort. ± std): EASE<sup>R</sup> (0.2785) hem BPR (0.2581) hem LightGCN'i (0.2575) tüm tohumlarda geçer. (b) Doğrulama kapasite denetimi (H14): BPR ve LightGCN'de gömme boyutu 4 katına çıkarıldığında (d = 256) EASE<sup>R</sup> üstünlüğü korunur.*

### Popülerlik ve katalog kapsaması kırılımı

![Popülerlik kırılımı](figures/sekil5_populerlik_kirilimi.png)

*Varsayılan eksende (a) baş-%20 isabet oranı, (b) kuyruk-%80 isabet oranı ve (c) Kapsama@10 dağılımları. Kırmızı halkalar erken platoda durdurulan LightGCN tohumlarını gösterir (önerilerin %99.9'u baş kümesinde sıkışır).*

---

## Ana bulgular

### Altı modelin doğrulama ve test karşılaştırması (Tablo 4)

Hücreler 5 eşleştirilmiş tohumun (2020–2024) ortalamasını (ve standart sapmasını) verir.

| Model | Varsayılan (Doğr.) R@10 | Varsayılan (Doğr.) NDCG@10 | Ayarlı (Doğr.) R@10 | Ayarlı (Doğr.) NDCG@10 | Ayarlı (Test) R@10 | Ayarlı (Test) NDCG@10 |
|---|---:|---:|---:|---:|---:|---:|
| **EASE<sup>R</sup>** | **0.2419** (±0.0074) | **0.2614** (±0.0070) | **0.2419** (±0.0073) | **0.2620** (±0.0067) | **0.2785** (±0.0077) | **0.3268** (±0.0061) |
| MultiVAE | 0.1980 (±0.0450) | 0.2136 (±0.0528) | 0.2366 (±0.0065) | 0.2458 (±0.0062) | — | — |
| LightGCN | 0.1910 (±0.0248) | 0.2080 (±0.0281) | 0.2322 (±0.0056) | 0.2474 (±0.0041) | 0.2575 (±0.0071) | 0.3020 (±0.0040) |
| BPR (rakip) | 0.2119 (±0.0090) | 0.2306 (±0.0104) | 0.2306 (±0.0059) | 0.2427 (±0.0041) | 0.2581 (±0.0055) | 0.2969 (±0.0057) |
| ItemKNN | 0.2075 (±0.0049) | 0.2242 (±0.0043) | 0.2154 (±0.0086) | 0.2317 (±0.0068) | 0.2442 (±0.0091) | 0.2866 (±0.0062) |
| NeuMF | 0.2055 (±0.0092) | 0.2235 (±0.0059) | 0.2115 (±0.0064) | 0.2224 (±0.0059) | 0.2321 (±0.0069) | 0.2693 (±0.0083) |
| Pop (referans) | 0.1153 (±0.0057) | 0.1255 (±0.0046) | 0.1153 (±0.0057) | 0.1255 (±0.0046) | — | — |

### EASE<sup>R</sup> eşleştirilmiş fark testleri ve kapasite denetimi (Tablo 5 ve Tablo 6)

| Karşılaştırma | Bölüm | Ölçüt | Δ (Ort. Fark) | %95 GA | Ham *p* | *p*<sub>Holm</sub> | Δ<sub>*s*</sub> > 0 |
|---|---|---|---:|---|---:|---:|:---:|
| EASE<sup>R</sup> − BPR (ayarlı) | Doğrulama | Recall@10 | **+0.0113** | [+0.0078, +0.0148] | <0.001 | **0.021** | 5/5 |
| EASE<sup>R</sup> − BPR (ayarlı) | Test | Recall@10 | **+0.0204** | [+0.0165, +0.0243] | <0.001 | **<0.001** | 5/5 |
| EASE<sup>R</sup> − BPR (ayarlı) | Test | NDCG@10 | **+0.0299** | [+0.0270, +0.0327] | <0.001 | **<0.001** | 5/5 |
| EASE<sup>R</sup> − LightGCN (ayarlı) | Test | Recall@10 | **+0.0210** | [+0.0187, +0.0233] | <0.001 | — (keşifsel) | 5/5 |
| EASE<sup>R</sup> − BPR (*d* = 128 / 256) | Doğrulama (H14) | Recall@10 | **+0.0080 / +0.0094** | [+0.0042, +0.0130] | 0.004 / 0.002 | ≤0.037 | 5/5 |
| EASE<sup>R</sup> − LightGCN (*d* = 128 / 256) | Doğrulama (H14) | Recall@10 | **+0.0083 / +0.0092** | [+0.0037, +0.0135] | 0.007 / 0.004 | ≤0.037 | 5/5 |

---

## Depo yapısı

| Klasör | İçerik |
|---|---|
| [`src/`](src/) | Deney koşucu betikleri (`rakip_kos.py`, `arama_kos.py`), kuyruk üreteçleri, veri hazırlama/doğrulama, H14 kapasite analizi ve koşum sarmalayıcısı (`src/runner/`) |
| [`analysis/`](analysis/) | İstatistiksel testler (Holm, TOST), Shapley bileşen ayrıştırması, sabır oynatması, popülerlik/aktivite kırılımları ve kanıt derleme betikleri |
| [`configs/`](configs/) | Model hiperparametre yapılandırmaları, arama uzayları ve protokol parametre dosyaları |
| [`preregistration/`](preregistration/) | Koşumlardan önce yazılmış ön-kayıtlı hipotez kartları (H01–H14), deney kuyrukları ve beklenti dosyaları |
| [`results/`](results/) | Tüm turların özet JSON/CSV/MD sonuçları, sıkıştırılmış `evidence.json.gz` kanıt tabanı ve test/kapasite tabloları (ağırlık dosyası içermez) |
| [`env/`](env/) | Sabitlenmiş Python ortamı kurulum kılavuzu ve sistem bilgisi |
| [`figures/`](figures/) | Bu README'de kullanılan yüksek çözünürlüklü Türkçe bulgu grafikleri ve grafik veri CSV'leri (`figures/data/`) |

Her klasörün içinde kısa bir Türkçe açıklama (`README.md`) yer alır.

---

## Kurulum

Windows 11 üzerinde Python 3.11 ve RecBole 1.2.1 (CPU koşumu) ile test edilmiştir.

```bash
python -m venv .venv
.venv\Scripts\activate            # Linux/macOS: source .venv/bin/activate
pip install -r requirements-lock.txt
```

Hızlı kurulum için yalnızca temel bağımlılıklar:

```bash
pip install -r requirements.txt
```

---

## Deneylerin yeniden üretilmesi

Örnek adımlar (ayrıntılı kuyruk komutları `preregistration/` altındaki JSONL kuyruk dosyalarındadır):

```bash
# 1. ML-100K veri setini indir ve doğrula
python src/veri_hazirla.py
python src/veri_denetim.py

# 2. Tek bir model koşumu örneği (RecBole 1.2.1)
python src/rakip_kos.py --help

# 3. 20 denemelik TPE hiperparametre araması
python src/arama_kos.py --help

# 4. İstatistiksel analizler (Holm, TOST, Shapley) ve H14 kapasite analizi
python src/h14_analiz.py
```

---

## Deney kanıtları

| Kanıt Öğesi | Konum |
|---|---|
| Ön-kayıtlı hipotez kartları (H01–H14) | `preregistration/` |
| Model yapılandırmaları ve arama uzayları | `configs/` |
| Birleşik makale kanıt dosyası | `results/evidence.json.gz` |
| Doğrulama, test ve H14 kapasite sonuçları | `results/` |
| İstatistik, Shapley ve sabır oynatma betikleri | `analysis/` |

---

## Veri seti

Deneylerde GroupLens tarafından yayımlanan **MovieLens-100K (ML-100K)** veri seti kullanılmıştır (<https://grouplens.org/datasets/movielens/100k/>). GroupLens lisans koşulları veri setinin yeniden dağıtılmasına izin vermediğinden ham veri dosyaları bu depoya eklenmemiştir; `src/veri_hazirla.py` betiği resmî kaynaktan indirip RecBole 1.2.1 atomik formatıyla içerik eşdeğerliğini doğrular.

---

## Lisans

- **Kod (`src/`, `analysis/`):** MIT Lisansı (bkz. [`LICENSE`](LICENSE)).
- **Deney kayıtları, ön-kayıtlar, grafikler ve dokümantasyon:** Creative Commons Attribution 4.0 International (CC BY 4.0).

---

## Atıf

Makale değerlendirme aşamasındadır; yayınlandığında eksiksiz BibTeX künyesi buraya eklenecektir.
