# Hipotez Sıralaması — K4

*Öncelik formülü: E[Δ R@10] × P(TUT) / maliyet (CPU-saat). Kaynak: manipulasyon-kutuphanesi.md sıralama ilkesi.
E[Δ], her kartın "en olası" aralığının merkezidir (literatür kaynaklı ya da türetilmiş; kartlarda yazılı).
P(TUT), Δ ≥ +0.008 ve eşleştirilmiş p < 0.05 olma olasılığının tasarımcı tahminidir. Bu tahmin özneldir ve kalibre
edilmemiştir; beklenen aralığın gürültü eşiğine (0.008) göre konumundan çıkarılmıştır. Sonuçlar geldikten sonra
P sütunu değiştirilmez; yeni turda yeni bir tablo eklenir.*

## Tur 1 (2026-10-10) — varsayılan eksen, ebeveyn `bpr-varsayilan` (0.2119 ± 0.0090, n=5)

| Sıra | Kart | Değişen tek şey | E[Δ] | P(TUT) | Maliyet (CPU-sa, tahmini) | Skor | Hedeflenen zayıflık |
|---|---|---|---|---|---|---|---|
| 1 | **H01** | BPR → ItemKNN (k=100, shrink=0) | +0.005 | 0.35 | 0.05 | **0.035** | Z3 (seyrek kullanıcı) + Z2 asimetrisi |
| 2 | **H03** | BPR → LightGCN (n_layers=2, reg=1e-5) | +0.007 | 0.40 | 0.5 (0.2–0.8) | **0.0056** | Z3; Z1'de ters yön riski |
| 3 | **H02** | BPR → NeuMF (varsayılan) | −0.015 | 0.05 | 0.3 (0.1–0.5) | **< 0** (zorunlu kol) | Doğrudan hedef yok. İkincil: Z1 kapsama (Pareto) |

**Neden bu sıra:**
- **H01 ilk sırada.** Maliyeti neredeyse sıfır (eğitim yok). Ayrıca kuyruğun ilk kolu olarak köprü ve
  TraditionalTrainer yolunu ucuzca sınar. Beklenen kazancın bir kısmı (≤0.005) Z2 asimetrisinden gelebilir;
  bu kısım H04 ile ayrıştırılacak.
- **H03 ikinci sırada.** Beklenen kazancı en yüksek kart, ama maliyeti H01'in ~10 katı ve ölçülmemiş.
  Varsayılan `n_layers=2`, literatürdeki en iyi değer olan 3'ün altında kalıyor; bu yüzden P sınırlı.
- **H02 üçüncü sırada.** Kazanç beklentisi negatif (Rendle 2020; RecBole-GNN ML-1M). Yine de tezin varsayılan
  tablosu ve ayarlı eksendeki karşılığı (H09) için **zorunlu koldur**. Bilgi değeri doğruluk–kapsama ödünleşimidir
  (Anelli 2022'de NeuMF'in IC değeri BPRMF'in ×1.20'si).
- Kuyruk sırası (hızlıdan yavaşa, erken hata yakalamak için): `itemknn-varsayilan` → `bpr-varsayilan`
  (eşleştirilmiş referans, deterministik tekrar) → `lightgcn-varsayilan` → `neumf-varsayilan`. Üç kart aynı
  kademeli kuyrukta (`tur1`) koşar. Beklenti dosyası: `kuyruk/tur1.beklenti.json`.
- Tur 1 toplamı: ≈0.9 CPU-saat (üst sınır 1.6; şef onayıyla 1.1–3.3), 4 kol × 5 seed + 3 duman = 23 koşum.

## Tur 2 (2026-10-10, Tur 1 sonucuna bakılmadan) — Z2 ayrıştırma kartları, ebeveyn = her modelin kendi varsayılanı

| Sıra | Kart | Değişen tek şey | E[Δ] | P(TUT) | P(Z2 bulgusu)\* | Maliyet (CPU-sa) | Skor | Hedeflenen zayıflık |
|---|---|---|---|---|---|---|---|---|
| 1 | **H04** | `bpr-varsayilan` + valid_metric Recall@10 | +0.004 | 0.10 | 0.60 | 0.12 | **0.0033** | Z2 (ölçülmüş: 0.0050 ± 0.0023) |
| 2 | **H06** | `neumf-varsayilan` + valid_metric Recall@10 | +0.003 | 0.08 | 0.45 | 0.3 (0.15–0.6) | **0.0008** | Z2 (BPR öncülü) |
| 3 | **H05** | `lightgcn-varsayilan` + valid_metric Recall@10 | +0.004 | 0.12 | 0.50 | 1.3 (0.85–1.7) | **0.0004** | Z2 (yavaş/dalgalı yakınsama) |

\* "Z2 bulgusu doğrulandı" ⇔ 0 < Δ < 0.008, p < 0.05 ve en az 4/5 seed'de Δ_s ≥ 0. Bu bir A12 protokol bulgusudur; kart
yine ÖLDÜR (kazanç yok) olarak kapanır.

**Neden bu tur, neden bu sıra:**
- Ayarlı eksen iki şeyi birlikte değiştiriyor: seçim metriği (MRR → R@10) ve hiperparametreler. Tek-değişken kuralı (M2) için
  her ayarlı kartın ebeveyni "aynı model + yalnız R@10 seçimi" olmalı. Tur 2 bu üç ebeveyni üretir. Skorlar düşük, çünkü
  kartlar "kazanç" için değil **ayrıştırma** için zorunludur. ItemKNN'de erken durdurma olmadığı için Z2 kartı yok;
  `itemknn-varsayilan` yapı gereği R@10 eşdeğeridir ve Tur 3'te bit-bit doğrulanır.
- Sıra skorla aynı. H04 en ucuz ve mekanik öngörüsü (seed başına Δ ≥ 0) en keskin kart. Override yolunu (valid_metric
  `--set`) ucuzca doğrular. H05 en pahalısı; **iki slotta** H04+H06 ile paralel koşar ve κ'yı ölçer. κ, Tur 3–4 bütçe kapısının girdisidir.
- **Mekanik ön-kayıt:** CPU determinizmi altında r10 kolu, ebeveyniyle aynı eğitim yörüngesini izler. Bu yüzden Δ < −0.004
  (p < 0.05) olursa İNCELE açılır; sonuç determinizm/köprü hatasıdır, bulgu değildir.
- Tur 2 toplamı ≈ 1.7 CPU-sa seri (1.1–2.5); 1 + 3 duman, 4 kol × 5 seed = 23 koşum. Beklenti: `kuyruk/tur2.beklenti.json`.
  Göreli LightGCN/NeuMF aralıkları Tur 1 bitince şef tarafından formülle eklenir.

## Tur 3 (2026-10-10, Tur 1 sonucuna bakılmadan) — ayarlı eksen I, ebeveyn = kendi "-r10" kolu

| Sıra (skor) | Kart | Değişen tek şey | E[Δ] | P(TUT) | Maliyet (CPU-sa) | Skor | Hedeflenen zayıflık / kaynak |
|---|---|---|---|---|---|---|---|
| 1 | **H09** | NeuMF {lr, dropout, mlp} ← 20 TPE | +0.025 | 0.75 | 2.6 (1.9–3.8) | **0.0072** | Varsayılan–ayarlı uçurumu (Berling 2025 NeuMF %+21) |
| 2 | **H07** | BPR {lr, weight_decay} ← 20 TPE | +0.004 | 0.25 | 0.6 (0.4–0.9) | **0.0017** | M3 `baseline_tuned`; Z1 (wd, nitel) |
| 3 | **H08** | ItemKNN {k, shrink} ← 20 TPE | +0.003 | 0.15 | 0.3 (0.25–0.35) | **0.0015** | Z1/Z3 (k, shrink); Berling ItemKNN %+2.0 |

**Koşum sırası skordan farklıdır ve bilinçli seçilmiştir:** hat dumanı → **H08 → H07 → H09**. Gerekçe:
(1) Üç kart da tezin tanımı gereği zorunlu; skor yalnız beklenen bilgiyi sıralıyor, hangi kartın koşulacağını belirlemiyor.
(2) Arama hattı yeni bir kod yolu (özel amaç fonksiyonu, `early_stop` kapalı, `n_startup_jobs=10`, seed-2019 split'i). Hata,
en ucuz aramada (ItemKNN, ~0.2 sa) yakalanmalı; en pahalı aramada (NeuMF, ~2 sa) değil.
(3) LightGCN araması (H10, Tur 4 kartı) aynı anda ikinci slotta koşar.
Beklenti: `kuyruk/tur3.beklenti.json` (doğrulama koşumları; arama kapıları kartlarda).

## Tur 4 (2026-10-10, Tur 1 sonucuna bakılmadan) — ayarlı eksen II

| Sıra | Kart | Değişen tek şey | E[Δ] | P(TUT) | Maliyet (CPU-sa) | Skor | Hedeflenen zayıflık / kaynak |
|---|---|---|---|---|---|---|---|
| 1 | **H10** | LightGCN {lr, n_layers, reg_weight} ← 20 TPE | +0.006 | 0.35 | 5.3 (4.0–6.8) | **0.0004** | Z3 (katman); varsayılan 3 düğmede de literatür en iyisinden uzak (RecBole-GNN ML-1M) |

**Neden en düşük skorlu kart en erken başlıyor:** H10 tezin ana kolu (sıralamanın tepesi için tahmin: LightGCN ≥ BPR).
Toplam sürenin uzun direği (~4 sa arama) olduğu için Tur 3'ün başında ikinci slotta başlar. Bu kart **asla 20 denemeden
kısa kesilmez** (M3). Bütçe aşımı Tur 5–7'den karşılanır. Beklenti: `kuyruk/tur4.beklenti.json` (çapraz-model referansı
`bpr-ayarli` kuyrukta tekrarlanır; kendi-varsayılan kıyası leaderboard'da).

## Maliyet tablosu (kalan ≈ 10 sa duvar; ayrıntı YOL-HARITASI.md "Bütçe özeti")

| Tur | Kartlar | Seri CPU-sa | Duvar (2 slot, κ=1.5) | Birikimli duvar |
|---|---|---|---|---|
| 2 | H04, H05, H06 | 1.7 [1.1–2.5] | ≈ 1.3 | 1.3 |
| 3 | H07, H08, H09 (arama + doğrulama) | 3.5 [2.5–5.0] | 2 slotta Tur 4 aramasıyla örtüşür | — |
| 4 | H10 (arama + doğrulama) | 5.3 [4.0–6.8] | Tur 3 + Tur 4 birlikte ≈ 6.6 | ≈ 7.9 |
| 5 | H11–H13 (ayarlı kazanan) | 1.2 | ≈ 0.9 | ≈ 8.8 |
| 8 | rezerv | — | ≈ 1.2 | ≈ 10.0 |
| 6 / 7 | ayna / protokol | 0.6 / 1.0 | yalnız tasarruf olursa | — |

Ön-kayıtlı maliyet kapısı: Tur 2 sonunda ölçülen κ ve H05 epoch sayılarıyla Tur 3+4 projeksiyonu > 6.5 sa duvar ise
arama epoch tavanı **bütün modellerde** 200→150 olur. Yine > 7.5 sa ise Tur 5 tek karta iner ve Tur 6–7 düşer.
`max_evals=20` hiçbir koşulda değişmez (kullanıcı kararı).

## Öldürülen kartlar
Henüz yok. Tur 1 sonucu bu dosya yazılırken bilinmiyordu (koşuyordu); bu yüzden H01–H03 kararları buraya Tur 1
tahlilinden sonra eklenir.

---

## Tur 5 (2026-10-12; K4 yeniden açıldı, kullanıcı isteği) — ayarlı eksen III: rakibi geçme adayları, ebeveyn `bpr-ayarli`

*Bu bölüm H11–H13 koşulmadan yazıldı. Tur 1–4 sonuçları ve ilk test açılışı (2026-10-11) BİLİNİYORDU. Aday seçimi bu bilgiyle
yapıldı; makalede beyan edilir. YOL-HARITASI'ndaki eski Tur 5 yer tutucuları (H11 negatif 1→4, H12 embedding 64→128,
H13 n_layers ±1) hiç kart olarak yazılmadı. Bu yer tutucular K4'ün 2026-10-11'de kapanmasıyla düştü. Kart id'leri H11–H13
yeni içerikle ilk kez kullanılıyor; kapanmış bir id yeniden kullanılmıyor.*

**Kapanmış kartlardan öğrenilen (bu turun sınırları):**
- **Varsayılan eksen (H01, H02, H03 ÖLDÜ):** H01 ItemKNN −0.0044, H02 NeuMF −0.0064 ve H03 LightGCN −0.0208, BPR'dan
  ayırt edilemedi. H03'ün kaybı model kaynaklı değil, sabır-10 erken durdurma artefaktıydı (Tur 4a: sabır kolu +0.0455, p .007).
- **Z2 kartları (H04, H05, H06 ÖLDÜ):** Seçim metriğinin bedeli 0.0035–0.0054. Bu bir protokol bulgusu, kazanç değil.
- **Ayarlı eksen I (H08, H09 ÖLDÜ):** H08 ItemKNN ayarla +0.0079 (p .064, eşiğin hemen altında). H09 NeuMF'te ayar ≈ varsayılan
  (−0.0002); Berling'in %+21'i burada tekrarlanmadı.
- **TUT alanlar (H07, H10):** H07 BPR ayarla +0.0117; H10 LightGCN ayarla +0.0475. Ama ayarlı eksende LightGCN − BPR yalnız
  +0.0016 (p .19; testte −0.0006, TOST eşdeğer).
- **Sonuç:** bu veri ve protokolde ayarlı BPR (0.2306) güçlü bir rakip. Çizge yayılımı (H10), nöral MF (H09) ve kosinüs
  öğe–öğe (H08) onu geçmedi. Tur 5 bu yüzden **farklı model ailelerine** geçiyor: tam ranklı doğrusal öğe–öğe regresyonu (EASE^R)
  ve çok terimli VAE. Çizge + karşıtsal model (NCL) yalnız yedek.

| Sıra | Kart | Değişen tek şey (ebeveyn `bpr-ayarli` 0.2306) | E[Δ] | P(TUT) | Maliyet (CPU-sa) | Skor | Hedeflenen zayıflık / kaynak |
|---|---|---|---|---|---|---|---|
| 1 | **H11** | BPR → EASE^R (λ ← 20 TPE) | +0.015 | 0.60 | 0.25 [0.2–0.3] | **0.036** | Z1 (P2 bandı; tam ranklı öğe–öğe); Anelli 2022 EASE/BPRMF %+16.9, Milogradskii 2024 %+5.1 |
| 2 | **H12** | BPR → MultiVAE ({lr, dropout, anneal_cap, mlp} ← 20 TPE) | +0.004 | 0.25 | 9.6 [3.6–16] | **0.0001** | Z1/Z3 (çok terimli olabilirlik, amortize kodlayıcı); Anelli %+10.2, Berling-RecBole yolu −0.004 |
| 3 | **H13** (koşullu) | BPR → NCL ({lr, ssl_reg, proto_reg, ssl_temp} ← 20 TPE; num_clusters 100) | +0.008 | 0.35 | 7.0 [6.1–8.6] | **0.0004** | Z1/Z3 (karşıtsal düzgünleştirme); Lin 2022 NCL/BPRMF %+14, ML-100K aktarım oranı 0.145 |

**Neden bu sıra:**
- **H11 açık farkla ilk sırada.** Kaynaklı yolların hepsi EASE^R'ı ayarlı BPR'ın üstüne koyuyor (+0.012 … +0.039). Maliyeti dakikalar
  düzeyinde ve kalan bütçeye sığan tek kart. Erken durdurma ve negatif örnekleme olmadığı için Z2 ve sabır artefaktlarının hiçbirine
  açık değil; bu turdaki en temiz karşıtlık bu. Kuyrukta ilk koşar, hattı (TraditionalTrainer + yeni protokol dosyası) da ucuzca sınar.
- **H12 ikinci sırada; formül skoru H13'ün altında olmasına rağmen.** Formüle göre H13 (0.0004) > H12 (0.0001). Yine de
  kullanıcının verdiği sıra korunuyor, çünkü:
  (i) H12 stok RecBole ile koşar. H13 ise ortam değişikliği (faiss-cpu kurulumu) ve aygıt uyum yaması gerektirir.
  (ii) H13'ün saf varsayılan kolu ML-100K'da çalışmaz (num_clusters 1000 > 944 kullanıcı); iki eksenli tasarımın varsayılan kolu sapmalı olur.
  (iii) H13'ün omurgası LightGCN. Bu veride LightGCN ≈ BPR olduğundan, bütün kazancı karşıtsal kayıplar taşımak zorunda.
  (iv) H13 tanımı gereği koşullu (yalnız H11 ve H12 geçemezse); H12 koşulsuz.
  Şefin H13'ü öne alma seçeneği var, ama ÖNERİLMEZ: ortam değişikliği rakibin koşumlarını da yeniden doğrulamayı gerektirir.
- **H12 koşulsuzdur (H11 TUT alsa da koşar).** Gerekçe: kazanınca durmak, sonuca bağlı bir durma kuralı olur. Ayrıca makaledeki
  "hangi güçlü modeller ayarlı BPR'ı geçiyor" tablosu iki aday ile daha bilgilendirici. Tek istisna maliyet kapısı (H12.md).
  Bütçe uzatma kararı **H11 sonucu görülmeden** verilmelidir.
- **H13 yalnız H11 ÖLDÜR ve H12 ÖLDÜR (ya da koşulmadı) ise koşar** (H13.md). Koşulsuz olasılığı ≈ 0.40 × 0.75 ≈ 0.30.

**Kuyruk sırası (tek slot, `--paralel 1`, Chrome kapalı):**
1. `ease-*` duman ×2 (determinizm)
2. `arama-ease`
3. `ease-varsayilan` ×5
4. `ease-ayarli` ×5
5. H11 kararı (leaderboard)
6. `multivae-varsayilan-kisa` duman ve maliyet kapısı
7. `arama-multivae`
8. `multivae-varsayilan` ×5
9. `multivae-ayarli` ×5
10. H12 kararı
11. [koşul sağlanırsa: faiss onayı → BPR s2020 ortam eşitlik dumanı → NCL duman/kapı → `arama-ncl` → `ncl-varsayilan` ×5 → `ncl-ayarli` ×5]
12. Test ikinci açılışı (yalnız kazanan)

Kuyruk beklenti dosyaları (`kuyruk/tur5-*.beklenti.json`) deney-yürütücü tarafından bu kartlardaki aralıklarla yazılır.

### Ön-kayıtlı karar ve test kuralı (üç kart için ortak; ayrıntı H11.md)
- **TUT** ⇔ Δ = ort_s(m-ayarli − bpr-ayarli) ≥ **+0.008** VE ham eşleştirilmiş t **p < 0.05** (n=5, s2020–2024, valid R@10)
  VE kartın tavanları aşılmadı. Holm karara girmez.
- **Holm, ana aile v2:** mevcut 22 test + koşulan her aday için 4 test (ayarlı R@10/NDCG vs bpr-ayarli; varsayılan R@10/NDCG
  vs bpr-varsayilan) → 26 / 30 / 34. Tur 5 alt ailesi (4/8/12 test) ayrıca raporlanır.
- **İki eksen tutarlılığı:** `<m>-varsayilan` (RecBole varsayılanı, MRR@10, sabır 10) − `bpr-varsayilan` aynı kuralla raporlanır;
  kart kararına girmez.
- **Test ikinci açılışı:** Kazanan, TUT alanlar arasında valid Δ'sı en büyük olandır (fark < 0.002 ise ucuz olan). Yalnız
  kazananın ayarlı kolu (5 seed) açılır; `bpr-ayarli` için k5-test koşumları yeniden kullanılır. TUT yoksa test açılmaz.
  **Çıkış A** ⇔ Δ_test ≥ +0.008 VE p < 0.05. Üçüncü açılış yok. Makalede "test ikinci kez açıldı" beyanı zorunlu.

### Tur 5 bütçe tablosu
Kullanılan ≈ **13.0 / 14** CPU-sa: K4 kapanışı ≈ 10.0, k5-test 2.72, k5-teshis-s2019 0.27 (orkestrasyon_durumu.md). Kalan ≈ **1.0 sa**.

| Kalem | Seri CPU-sa merkez [aralık] | Kalan bütçeye sığar mı? |
|---|---|---|
| H11 EASE (arama + 2 kol × 5 + duman) | 0.25 [0.2–0.3] | **evet** |
| H12 MultiVAE (arama + 2 kol × 5 + duman) | 9.6 [3.6–16] | **hayır → BÜTÇE UZATMASI GEREKİR** |
| H13 NCL (koşullu; arama + 2 kol × 5 + ortam dumanları) | 7.0 [6.1–8.6] | hayır; koşul sağlanırsa ayrıca uzatma |
| Test ikinci açılışı (yalnız kazanan, 5 koşum) | EASE 0.05 · MultiVAE ≈ 2 · NCL ≈ 2 | kazanana bağlı |
| **Beklenen toplam** (H13 olasılığı 0.30 ile ağırlıklı) | ≈ **12 sa** | |

**Öneri (şef/kullanıcı kararı; H11 sonucu görülmeden):** bütçe 14 → **26 CPU-sa** (H11 + H12 + test + ≈1.5 sa rezerv).
H13'ün koşulu sağlanırsa ayrıca +9 sa'lik bir uzatma kararı gerekir. Bu karar, H13'ün tanımı gereği H11/H12 sonuçlarından
sonra verilir. Uzatma onaylanmazsa: H11 koşar, H12 ve H13 "koşulmadı (bütçe)" olarak kapanır ve makalede beyan edilir.

---

## Tur 6 (2026-10-14; hakem-yeni-tur1 B6 üzerine EK KART) — kapasite denetimi, YALNIZ doğrulama

*Bu bölüm H14 koşulmadan yazıldı (embedding_size ≠ 64 koşumu yok). H11 TUT, H12 ÖLDÜR, H13 koşulmadı; iki test açılışı yapıldı.
K5 kararı A (ease-ayarli). Bu tur kazanç aramıyor; rakip lehine bir dayanıklılık denetimi yapıyor. Test açılmaz (H11 test kuralı 4).*

**Kapanmış kartlardan öğrenilen (bu kartın sınırları):**
- **H11 TUT** (ease − bpr-ayarli +0.0113, p .00084, 5/5): ana bulgu. Hakem B6, bunun kapasite asimetrisinden (d=64 ↔ 1683² ağırlık)
  kaynaklanıp kaynaklanmadığını soruyor.
- **H12 öldü**, çünkü multivae − bpr-ayarli +0.0060 (p .081) kaldı, +0.008 eşiğinin altında. MultiVAE'nin 2.14 M parametresi
  BPR'ı anlamlı marjla geçmeye yetmedi. Bu, "parametre sayısı tek başına açıklamaz" yönünde zayıf bir işaret (nedensel değil).
- **H10:** LightGCN'in ayar kazancının ~%96'sı sabırdan geldi; hp araması ölçülebilir katkı vermedi. Kapasite (d) hiç aranmadı;
  protokol bunu "aranmayanlar" olarak beyan etmişti.
- **H13 koşulmadı** (ön-kayıtlı koşul sağlanmadı: H11 TUT).

| Sıra | Kart | Değişen tek şey | E[Δ_kap] | P(kapasite TUT)\* | P("dayanıklı")\*\* | Maliyet (koşum-sa) | Skor (formül) | Hedeflenen soru / kaynak |
|---|---|---|---|---|---|---|---|---|
| 1 | **H14** | `bpr-ayarli` / `lightgcn-ayarli` + embedding_size 64 → {128, 256} (4 kol) | +0.001 / 0.000 | 0.07 | 0.45 | 5.7 [3.8–8.3] | **≈ 1e-5** | Hakem B6 (bloklayıcı; 1 numaralı itiraz). Rendle 2022 iALS d=512 > EASE (ML-20M); Milogradskii 2024 BPR d 512–1024 |

\* Herhangi bir kolda Δ_kap ≥ +0.008 VE p < .05. \*\* Dört kolun hepsinde ease − kol ≥ +0.008 VE p < .05 (H14 ana kuralı).

**Neden koşulmalı (formül skoru düşük olmasına rağmen):** Formül kazanç beklentisini ölçüyor. Bu kartın değeri ise bilgi: hakem
raporuna göre yapılmazsa "1 numaralı itiraz açık kalır" ve Q1 çıtası için gereken iki deneyden biri bu. İki sonucun ikisi de
makaleye girer. "Dayanıklı" çıkarsa B6 itirazı d≤256'da kapanır. "Kapasiteyle kapanabilir" çıkarsa üstünlük iddiası daraltılır.
Kart H07 gibi zorunlu bir kontrol koludur.

**Tasarım riski (koşumdan önce kayda geçiyor):** LightGCN'in EASE'e marjı (+0.0097) eşiğin yalnız 0.0017 üstünde. Kapasite
etkisi sıfır olsa bile gürültü, LightGCN kollarını eşik altına itebilir. Bu yüzden ana kural (orkestratör tanımı) muhafazakârdır:
yanlış yönde hata, EASE aleyhine yapılır. Kol başına E1–E4 / K+ K0 K− alt etiketleri, "kapasiteyle kapandı" ile "gürültüyle eşik
altına indi" durumlarını makale cümlesinde ayırmak için ön-kaydedildi (H14.md).

**Kuyruk:** `tur6-kapasite`, 34 satır, `kos --kademeli`, `--paralel 1`, Chrome kapalı. Sıra:
- aşama 1: 4 duman;
- aşama 2/3: seed başına `ease-ayarli` → `bpr-ayarli` → bpr-d128 → bpr-d256 → lightgcn-d128 → lightgcn-d256 (ucuzdan pahalıya).

Beklenti: `kuyruk/tur6-kapasite.beklenti.json`. Koşullu BPR-d512 kolu (H14 ablasyon (i)) ayrı bir kuyruktur. Yalnız ön-kayıtlı
koşul sağlanırsa üretilir, ≈ 0.3 sa.

**Bütçe:** Tahmini kullanılan ≈ 15–16 / 26 koşum-sa. Bu, Tur 5 kalemlerinin B3'teki `C.kuyruk.*` değerleriyle toplanmasından
geliyor; şef kesinleştirir. H14 ≈ 5.7 sa [3.8–8.3]; koşullu d512 ≈ 0.3 sa. En kötü durumda kalan ≈ 2 sa. Sert sınır: kuyruk toplamı > 9.0 sa → DUR.

### Öldürülen kartlar (güncel)
- **H01, H02, H03** öldü: Δ < 0.008, BPR'dan ayırt edilemedi. H03'ün kaybının nedeni sabır-10 artefaktıydı.
- **H04, H05, H06** öldü: Z2 bedeli 0.0035–0.0054. Bu kazanç değil, protokol bulgusu.
- **H08** öldü: ayar kazancı +0.0079, p .064, eşiğin hemen altında.
- **H09** öldü: NeuMF'te ayarlı ≈ varsayılan (−0.0002).
- **H12** öldü: multivae − bpr-ayarli +0.0060, p .081 (eşik altı).
- **H13** koşulmadı: koşulu sağlanmadı.
