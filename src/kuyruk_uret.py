# -*- coding: utf-8 -*-
"""K4b KUYRUK ÜRETECİ — Tur 2/3/4 kuyruk satırlarını kartlara (H04–H10) ve ön-kayıtlı beklenti dosyalarına
(kuyruk/tur2|tur3|tur4.beklenti.json) BİREBİR uygun yazar. Satırlar `SK/kuyruk.py --kok WS ekle` ile eklenir;
kuyruğu BAŞLATMAZ (kosum-izleme.md K1: yalnız şef başlatır). Beklenti dosyalarını DEĞİŞTİRMEZ, yalnız okur ve
satır planının onlarla uyumunu (aşama no, min_kosum, kurallardaki varyant/referans adları) denetler.

Kuyruklar (seçim gerekçesi: README varyantlar/bpr-ayarli/README.md "Kuyruk tasarımı"):
  tur2           Z2 kolları H04–H06 + bpr-varsayilan referansı; aşama 1/2/3; `kos --kademeli` (tur2.beklenti.json)
  tur3-arama     H08 → H07 → H09 aramaları (arama_kos.py, seed 2019, 20 deneme). Beklenti dosyası YOK →
                 `kos` (kademeli değil). Kapılar arama_kos.py içinde: rc 5 süre · 6 deneme≠20 · 7 skor aralığı · 8 test_
  tur3           H07–H09 DOĞRULAMA + referanslar; aşama 1/2/3; `kos --kademeli` (tur3.beklenti.json). Arama
                 run'ları rc=0 + en_iyi.json (duman değil, gerceklesen=max_evals) olmadan ÜRETİLMEZ.
  tur4-arama     H10 LightGCN araması (deneme aşımında 'basarisiz', toplam 6.0 sa yumuşak uyarı)
  tur4           H10 DOĞRULAMA + bpr-ayarli çapraz referansı; `kos --kademeli` (tur4.beklenti.json)
Tur 5 (2026-10-12, deney-yurutucu; kartlar H11 EASE, H12 MultiVAE; protokol arama_protokolu-v3.json):
  tur5-varsayilan     H11 varsayılan eksen: ease-varsayilan + bpr-varsayilan referansı; aşama 1/2/3 (tur5-varsayilan.beklenti.json)
  tur5-arama          H11 arama-ease (v3, deneme sınırı 3 dk, aşımda dur, --en-iyi-aralik 0.10 0.28)
  tur5                H11 DOĞRULAMA: ease-ayarli + bpr-ayarli çapraz referansı (tur5.beklenti.json); arama bittikten sonra
  tur5-mv-varsayilan  H12 varsayılan eksen: multivae-varsayilan + bpr-varsayilan referansı (tur5-mv-varsayilan.beklenti.json)
  tur5-mv-arama       H12 arama-multivae (v3, 70 dk/deneme basarisiz, 9 sa uyarı, 660 dk sert)
  tur5-mv             H12 DOĞRULAMA: multivae-ayarli + bpr-ayarli (tur5-mv.beklenti.json); arama bittikten sonra
  (H12 duman öncül bulgusu n_train_batch=1 → şef kararı 2026-10-12: ön-kayıtlı haliyle koşulur, sınırlılık beyanı)
  H11 ve H12 ayrı kuyruklardır: bir kartın aşama-2 İHLAL'i ötekinin aşama 3'ünü bloke etmez (SIRALAMA Tur 5 sırası).
Tur 6 (2026-10-14, hipotez-tasarimcisi; kart H14 kapasite denetimi, hakem-yeni-tur1 B6; YALNIZ doğrulama):
  tur6-kapasite       H14: bpr-ayarli / lightgcn-ayarli seçilen hp sabit + YALNIZ embedding_size 64 → {128, 256};
                      referanslar ease-ayarli + bpr-ayarli (deterministik tekrar); aşama 1/2/3 (tur6-kapasite.beklenti.json).
                      Test kilidi KAPALI (--test-kilidi-ac eklenmez). Hiçbir secilen_konfig.json yeniden yazılmaz.
  --kuru --sahte-arama <m>=<en_iyi.json>: doğrulama planını sahte bir arama sonucuyla sınar (yalnız --kuru ile).
Ebeveyn run_id'leri WS/runs/*/config.json + .done'dan OTOMATİK: (varyant, seed) eşleşmesi, rc=0, metrics var, en yeni
(run_id zaman damgası). Eksik ebeveyn/arama varsa HİÇBİR satır yazılmaz, eksikler basılır, rc=2.

Kullanım:
  PY scripts/kuyruk_uret.py tur2 --kuru          # dry-run: satır planı + uyum denetimi, dosya yazmaz
  PY scripts/kuyruk_uret.py tur3-arama           # kuyruk/tur3-arama.jsonl yazar (varsa reddeder)
  PY scripts/kuyruk_uret.py tur3 [--kuru]        # aramalar bittikten sonra
  PY scripts/kuyruk_uret.py tur6-kapasite --kuru # H14 planı (34 satır beklenir: 4 duman + 12 + 18)
Çıkış: 0 tamam · 2 eksik ebeveyn/arama · 3 kuyruk dosyası zaten var · 4 kuyruk koşulmaz (seçilen = varsayılan)
       · 5 beklenti uyumsuzluğu
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
WS = Path(__file__).resolve().parents[1]
SK = WS / "src" / "runner"
PY = os.environ.get("PYTHON", sys.executable).replace("\\", "/")
RAKIP = (WS / "src" / "rakip_kos.py").as_posix()
ARAMA = (WS / "src" / "arama_kos.py").as_posix()
PROTOKOL = WS / "preregistration" / "search_protocol" / "arama_protokolu-v2.json"  # v2 (2026-10-10): stopping_step=25 ayarlı eksende
PROTOKOL_V3 = WS / "preregistration" / "search_protocol" / "arama_protokolu-v3.json"  # v3 (2026-10-12): v2 + EASE/MultiVAE/NCL
A2, A3 = ["2020", "2021"], ["2022", "2023", "2024"]
SAHTE_ARAMA = {}  # --kuru --sahte-arama m=yol (yalnız kuru sınama; gerçek yazımda yasak)

# Canlı erken-durdurma kuralları: tur1-v2 ile aynı (aynı modelin ebeveyn koluyla aynı izleme)
K_KISA = {"nan_kes": True, "sabit_sn": 120, "ilerleme_zorunlu_sn": 300}
K_TAM = {"nan_kes": True, "min_adim": 30, "alt_sinir": {"valid_recall@10": 0.05}, "sabit_sn": 120,
         "ilerleme_zorunlu_sn": 300}
K_ARAMA = {"nan_kes": True, "sabit_sn": 600, "ilerleme_zorunlu_sn": 900}
R10 = "valid_metric=Recall@10"
SABIR = "stopping_step=25"  # protokol v2: yalnız ayarlı eksen satırlarına (arama + doğrulama) eklenir

MODEL = {"bpr": "BPR", "itemknn": "ItemKNN", "neumf": "NeuMF", "lightgcn": "LightGCN", "ease": "EASE", "multivae": "MultiVAE"}
# satır zaman sınırı (dk), kaynak: kartlar
# ease: kapalı form, duman 11–41 s (2026-10-12) → ItemKNN ile aynı 5 dk. multivae: ölçülen 0.07–0.27 s eğitim + ~1.3 s
# değerlendirme / epoch (duman 2026-10-12, n_train_batch=1) × ≤300 epoch ≈ 8–10 dk → 25 dk (varsayılan), 30 dk (ayarlı, mlp [600,200])
ZAMAN_TAM = {"bpr": 30.0, "itemknn": 5.0, "neumf": 35.0, "lightgcn": 50.0, "ease": 5.0, "multivae": 25.0}
ZAMAN_AYARLI = {"bpr": 30.0, "itemknn": 5.0, "neumf": 45.0, "lightgcn": 60.0, "ease": 5.0, "multivae": 30.0}
ARAMA_SATIR = {  # (hipotez, deneme sınırı dk, aşımda, toplam yumuşak uyarı sa, kuyruk sert sınırı dk) — kartlar
    "itemknn": ("H08", 3, "dur", None, 60.0),
    "bpr": ("H07", 10, "dur", None, 60.0),
    "neumf": ("H09", 20, "dur", 3.5, 400.0),
    "lightgcn": ("H10", 35, "basarisiz", 6.0, 700.0),
    "ease": ("H11", 3, "dur", None, 60.0),               # H11: tek deneme > 3 dk → DUR (teşhis)
    "multivae": ("H12", 70, "basarisiz", 9.0, 660.0),    # H12: > 70 dk deneme başarısız; 9 sa uyarı; toplam > 11 sa → DUR
}
YENI_MODEL = {"ease", "multivae"}  # v3 protokolüyle aranır; diğerleri v2 (yeniden aranmaz)
# MultiVAE: epoch başına 1 güncelleme (UserDataLoader, ölçüldü) → 30. epochta yalnız 30 adım; R@10 ≥ 0.05 alt sınırı
# en erken 100. adımda denetlenir (3 adımda 0.046 ölçüldü). Öbür alanlar K_TAM ile aynı.
K_TAM_MV = {"nan_kes": True, "min_adim": 100, "alt_sinir": {"valid_recall@10": 0.05}, "sabit_sn": 120,
            "ilerleme_zorunlu_sn": 300}


def run_indeksi():
    idx = {}
    for d in (WS / "runs").iterdir():
        cfg, done = d / "config.json", d / ".done"
        if not (d.is_dir() and cfg.exists() and done.exists()):
            continue
        try:
            c = json.loads(cfg.read_text(encoding="utf-8")); j = json.loads(done.read_text(encoding="utf-8"))
        except Exception:
            continue
        if j.get("rc") != 0 or not j.get("metrics_var"):
            continue
        k = (c.get("varyant"), str(c.get("seed")))
        if k not in idx or c["run_id"] > idx[k]:
            idx[k] = c["run_id"]
    return idx


class Plan:
    def __init__(self, ad):
        self.ad, self.satirlar, self.eksik, self.notlar, self.kopyala = ad, [], [], [], []
        self.atlanan = set()  # protokol secim_kurali gereği eklenmeyen varyantlar (ön-kayıtlı durum → UYARI)
        self.idx = run_indeksi()

    def ebeveyn(self, varyant, seed, satir_adi):
        if varyant is None:
            return None
        r = self.idx.get((varyant, str(seed)))
        if r is None:
            self.eksik.append(f"ebeveyn yok: {varyant} s{seed} (satır {satir_adi} s{seed})")
            return "<EKSIK>"
        return r

    def ekle(self, asama, varyant, seed, hipotez, eb_varyant, komut, zaman, kural, etiket):
        self.satirlar.append({"asama": asama, "varyant": varyant, "seed": str(seed), "hipotez": hipotez,
                              "ebeveyn": self.ebeveyn(eb_varyant, seed, varyant), "eb_varyant": eb_varyant,
                              "komut": komut, "zaman": zaman, "kural": kural, "etiket": etiket})


def rk(model, seed, sets=(), params=None):
    k = [PY, RAKIP, "--model", MODEL[model], "--config", "varsayilan.yaml", "--seed", str(seed), "--run-dir", "{RUN_DIR}"]
    if params:
        k += ["--params-json", params]
    for s in sets:
        k += ["--set", s]
    return k


def arama_sonucu(plan, m):
    """arama-<m> s2019 en yeni rc=0 run → en_iyi.json. Dönüş: (yol, en_iyi) ya da (None, None).
    Tur 5 (v3 modelleri) protokol değerleri v3'ten okunur (max_evals/arama_seed v2 ile aynı). --sahte-arama
    yalnız --kuru'da: run indeksi yerine verilen dosya okunur, kopyalama planı 'SAHTE' işaretlenir."""
    P = json.loads((PROTOKOL_V3 if m in YENI_MODEL else PROTOKOL).read_text(encoding="utf-8"))
    if m in SAHTE_ARAMA:
        yol = Path(SAHTE_ARAMA[m]).resolve()
        r = f"SAHTE:{yol.name}"
        plan.notlar.append(f"arama-{m}: SAHTE en_iyi ({yol}) — yalnız kuru sınama")
    else:
        r = plan.idx.get((f"arama-{m}", "2019"))
        if r is None:
            kuy = {"lightgcn": "tur4-arama", "ease": "tur5-arama", "multivae": "tur5-mv-arama"}.get(m, "tur3-arama")
            plan.eksik.append(f"arama yok: arama-{m} s2019 rc=0 (kuyruk {kuy})")
            return None, None
        yol = WS / "runs" / r / "en_iyi.json"
    if not yol.exists():
        plan.eksik.append(f"{r}: en_iyi.json yok"); return None, None
    e = json.loads(yol.read_text(encoding="utf-8"))
    hatalar = []
    if e.get("duman"):
        hatalar.append("duman araması")
    if e.get("gerceklesen_deneme") != P["max_evals"]:
        hatalar.append(f"gerceklesen_deneme {e.get('gerceklesen_deneme')} ≠ {P['max_evals']}")
    if e.get("arama_seed") != P["arama_seed_split"]:
        hatalar.append(f"arama_seed {e.get('arama_seed')}")
    if not e.get("parametreler"):
        hatalar.append("parametre yok")
    if hatalar:
        plan.eksik.append(f"{r}: geçersiz arama ({'; '.join(hatalar)}) → İNCELE")
        return None, None
    plan.notlar.append(f"arama-{m}: {r} seçilen {e['parametreler']} s2019 R@10 {e['s2019_valid_recall@10']} "
                       f"(deneme {e['gerceklesen_deneme']}, benzersiz {e['benzersiz_konfig']}, kesik {e['kesik_deneme']}, "
                       f"başarısız {e['basarisiz_deneme']}{', BUTCE-ASILDI' if e.get('butce_asildi') else ''})")
    plan.kopyala.append((yol, WS / "configs" / "variants" / f"{m}-ayarli" / "secilen_konfig.json", r))
    return yol.as_posix(), e


# ───────────────────────── planlar ─────────────────────────
def plan_tur2():
    p = Plan("tur2")
    kart = {"bpr": "H04", "lightgcn": "H05", "neumf": "H06"}
    for m in ("bpr", "lightgcn", "neumf"):
        p.ekle(1, f"{m}-varsayilan-r10-kisa", "2020", kart[m], f"{m}-varsayilan", rk(m, 2020, [R10, "epochs=3"]),
               5.0, K_KISA, f"duman {kart[m]}: {MODEL[m]} varsayilan.yaml + valid_metric=Recall@10, epochs=3")
    for asama, seeds in ((2, A2), (3, A3)):
        for s in seeds:
            p.ekle(asama, "bpr-varsayilan", s, None, "bpr-varsayilan", rk("bpr", s), ZAMAN_TAM["bpr"], K_TAM,
                   "referans kol: bpr-varsayilan ayni kuyrukta deterministik tekrar")
            for m in ("bpr", "lightgcn", "neumf"):
                p.ekle(asama, f"{m}-varsayilan-r10", s, kart[m], f"{m}-varsayilan", rk(m, s, [R10]), ZAMAN_TAM[m],
                       K_TAM, f"{kart[m]}: {MODEL[m]} varsayilan, valid_metric MRR@10 -> Recall@10 (tek degisken)")
    return p


def plan_arama(ad, modeller):
    p = Plan(ad)
    for m in modeller:
        h, dk, asim, uyari, sert = ARAMA_SATIR[m]
        prot = PROTOKOL_V3 if m in YENI_MODEL else PROTOKOL
        k = [PY, ARAMA, "--model", MODEL[m], "--hyper", f"{m}.hyper", "--run-dir", "{RUN_DIR}", "--protokol", prot.as_posix(),
             "--deneme-siniri-dk", str(dk), "--deneme-asiminda", asim]
        if uyari:
            k += ["--toplam-uyari-sa", str(uyari)]
        if m in YENI_MODEL:  # H11/H12 arama kapısı açıkça (arama_kos varsayılanıyla aynı değer)
            k += ["--en-iyi-aralik", "0.10", "0.28"]
        p.ekle(3, f"arama-{m}", "2019", h, None, k, sert, K_ARAMA,
               f"{h} arama: {MODEL[m]} TPE 20 deneme, n_startup 10, rstate 2019, seed-2019 split, valid R@10, epoch tavani 200")
    p.notlar.append(f"{ad}: beklenti dosyası yok → şef `kos {ad}` (kademeli DEĞİL); kapılar arama_kos.py rc'sinde (5/6/7/8)")
    return p


def plan_tur3():
    p = Plan("tur3")
    kart = {"bpr": "H07", "itemknn": "H08", "neumf": "H09"}
    eb = {"bpr": "bpr-varsayilan-r10", "itemknn": "itemknn-varsayilan", "neumf": "neumf-varsayilan-r10"}
    prm, atla = {}, set()
    for m in ("bpr", "itemknn", "neumf"):
        yol, e = arama_sonucu(p, m)
        prm[m] = yol or "<EKSIK en_iyi.json>"
        if e and e.get("varsayilan_ile_ayni"):
            atla.add(m)
            p.atlanan.update({f"{m}-ayarli", f"{m}-ayarli-kisa"})
            p.notlar.append(f"{m}-ayarli EKLENMEDİ: seçilen = varsayılan (protokol secim_kurali); ayarlı satır = "
                            f"{eb[m]} koşumları; min_kosum UYARI verebilir, şef kayda geçirir")
    ayarli = [m for m in ("bpr", "itemknn", "neumf") if m not in atla]
    for m in ayarli:
        p.ekle(1, f"{m}-ayarli-kisa", "2020", kart[m], eb[m], rk(m, 2020, [R10, SABIR, "epochs=3"], prm[m]), 5.0, K_KISA,
               f"duman {kart[m]}: {MODEL[m]} secilen hp (en_iyi.json) + valid_metric=Recall@10, epochs=3")

    def ref(asama, s, m):
        v = f"{m}-varsayilan-r10"
        p.ekle(asama, v, s, None, eb[m] if m == "itemknn" else v, rk(m, s, [R10]), ZAMAN_TAM[m],
               K_KISA if m == "itemknn" else K_TAM,
               f"referans kol: {v} deterministik tekrar" + (" (itemknn-varsayilan ile yapi geregi ozdes, H08)"
                                                            if m == "itemknn" else ""))
    for asama, seeds, refler in ((2, A2, ("bpr", "itemknn", "neumf")), (3, A3, ("bpr", "itemknn"))):
        for s in seeds:
            for m in ayarli:
                p.ekle(asama, f"{m}-ayarli", s, kart[m], eb[m], rk(m, s, [R10, SABIR], prm[m]), ZAMAN_AYARLI[m],
                       K_KISA if m == "itemknn" else K_TAM,
                       f"{kart[m]}: {MODEL[m]} hp = seed-2019 TPE 20 deneme secimi (tek degisken; ebeveyn {eb[m]})")
            for m in refler:
                ref(asama, s, m)
    return p


def plan_tur4():
    p = Plan("tur4")
    yol_l, e_l = arama_sonucu(p, "lightgcn")
    yol_b, e_b = arama_sonucu(p, "bpr")
    if e_l and e_l.get("varsayilan_ile_ayni"):
        p.notlar.append("lightgcn seçilen = varsayılan → tur4 KOŞULMAZ (tur4.beklenti); ayarlı satır = lightgcn-varsayilan-r10")
        p.kosulmaz = True
        return p
    if e_b and e_b.get("varsayilan_ile_ayni"):
        p.eksik.append("bpr-ayarli seçilen = varsayılan: çapraz referans tanımsız (tur4.beklenti bpr-ayarli bekliyor) → şef")
    yl, yb = yol_l or "<EKSIK en_iyi.json>", yol_b or "<EKSIK en_iyi.json>"
    p.ekle(1, "lightgcn-ayarli-kisa", "2020", "H10", "lightgcn-varsayilan-r10", rk("lightgcn", 2020, [R10, SABIR, "epochs=3"], yl),
           5.0, K_KISA, "duman H10: LightGCN secilen hp (en_iyi.json) + valid_metric=Recall@10, epochs=3")
    for asama, seeds in ((2, A2), (3, A3)):
        for s in seeds:
            p.ekle(asama, "lightgcn-ayarli", s, "H10", "lightgcn-varsayilan-r10", rk("lightgcn", s, [R10, SABIR], yl),
                   ZAMAN_AYARLI["lightgcn"], K_TAM,
                   "H10: LightGCN hp = seed-2019 TPE 20 deneme secimi (tek degisken; ebeveyn lightgcn-varsayilan-r10)")
            p.ekle(asama, "bpr-ayarli", s, None, "bpr-ayarli", rk("bpr", s, [R10, SABIR], yb), ZAMAN_AYARLI["bpr"], K_TAM,
                   "capraz referans: bpr-ayarli deterministik tekrar (tur3 ile ayni olmali; M3c tavani)")
    return p


# ───────────────────────── Tur 5 (H11 EASE, H12 MultiVAE) ─────────────────────────
KART5 = {"ease": "H11", "multivae": "H12"}


def k_model(m, tam=True):
    """Canlı kural: EASE tek adım (TraditionalTrainer) → K_KISA (ItemKNN gibi); MultiVAE 1 güncelleme/epoch → K_TAM_MV."""
    if m == "ease":
        return K_KISA
    if m == "multivae":
        return K_TAM_MV if tam else K_KISA
    return K_TAM if tam else K_KISA


def plan_tur5_varsayilan(ad, m):
    """Varsayılan eksen kolu (kartın 'Eşlik eden kol'): rakip_kos --model <M> --config varsayilan.yaml, override YOK
    (valid_metric MRR@10, sabır 10, epochs 300). Ebeveyn bpr-varsayilan (aynı seed). Referans bpr-varsayilan
    beklenti_kontrol için aynı kuyrukta deterministik olarak yeniden koşulur (tur1 ile aynı tasarım)."""
    p = Plan(ad)
    h = KART5[m]
    p.ekle(1, f"{m}-varsayilan-kisa", "2020", h, "bpr-varsayilan", rk(m, 2020, ["epochs=3"]), 5.0, K_KISA,
           f"duman {h}: {MODEL[m]} varsayilan.yaml, epochs=3" + (" (TraditionalTrainer: etkisiz)" if m == "ease" else ""))
    for asama, seeds in ((2, A2), (3, A3)):
        for s in seeds:
            p.ekle(asama, f"{m}-varsayilan", s, h, "bpr-varsayilan", rk(m, s), ZAMAN_TAM[m], k_model(m),
                   f"{h} varsayilan eksen: BPR -> {MODEL[m]} (RecBole 1.2.1 varsayilani, MRR@10, sabir 10; tek degisken model sinifi)")
            p.ekle(asama, "bpr-varsayilan", s, None, "bpr-varsayilan", rk("bpr", s), ZAMAN_TAM["bpr"], K_TAM,
                   "referans kol: bpr-varsayilan ayni kuyrukta deterministik tekrar")
    return p


def plan_tur5_dogrulama(ad, m):
    """Ayarlı eksen doğrulaması: <m>-ayarli × s2020–2024, hp = arama-<m> en_iyi.json (--params-json; kartın
    `--set <hp>=<x>` satırının JSON-tipli karşılığı) + valid_metric R@10, sabır 25, epochs 300 (kart komutu).
    Çapraz referans bpr-ayarli: tur3/tur4 komutuyla birebir (bit-bit tekrar beklenir)."""
    p = Plan(ad)
    h = KART5[m]
    yol, e = arama_sonucu(p, m)
    yb, e_b = arama_sonucu(p, "bpr")
    # bpr-ayarli/secilen_konfig.json Tur 3 kaydıdır; yeniden yazılmaz (yalnız yeni modelin kaydı kopyalanır)
    p.kopyala = [x for x in p.kopyala if x[1].parent.name != "bpr-ayarli"]
    if e and e.get("varsayilan_ile_ayni"):
        p.notlar.append(f"{m} seçilen = varsayılan → {ad} KOŞULMAZ (protokol secim_kurali); ayarlı satır = {m}-varsayilan-r10-s25 gerekir → şef")
        p.kosulmaz = True
        return p
    if e_b and e_b.get("varsayilan_ile_ayni"):
        p.eksik.append("bpr-ayarli seçilen = varsayılan: çapraz referans tanımsız → şef")
    ym, yb = yol or "<EKSIK en_iyi.json>", yb or "<EKSIK en_iyi.json>"
    p.ekle(1, f"{m}-ayarli-kisa", "2020", h, "bpr-ayarli", rk(m, 2020, [R10, SABIR, "epochs=3"], ym), 5.0, K_KISA,
           f"duman {h}: {MODEL[m]} secilen hp (en_iyi.json) + valid_metric=Recall@10, stopping_step=25, epochs=3")
    for asama, seeds in ((2, A2), (3, A3)):
        for s in seeds:
            p.ekle(asama, f"{m}-ayarli", s, h, "bpr-ayarli", rk(m, s, [R10, SABIR, "epochs=300"], ym), ZAMAN_AYARLI[m],
                   k_model(m), f"{h}: BPR-ayarli -> {MODEL[m]}-ayarli (her biri kendi seed-2019 TPE 20 deneme secimi; ebeveyn bpr-ayarli)")
            p.ekle(asama, "bpr-ayarli", s, None, "bpr-ayarli", rk("bpr", s, [R10, SABIR], yb), ZAMAN_AYARLI["bpr"], K_TAM,
                   "capraz referans: bpr-ayarli deterministik tekrar (tur3/tur4 ile bit-bit ayni olmali)")
    return p


# ───────────────────────── Tur 6 (H14 kapasite denetimi; hakem-yeni-tur1 B6) ─────────────────────────
KAP_MODEL = ("bpr", "lightgcn")
KAP_D = (128, 256)
N_SATIR_SUTUN = 944 + 1683  # RecBole dolgulu kullanıcı + öğe satırı; n_param = 2627·d (d=64 → 168128, ölçülen)
# satır zaman sınırı (dk), kaynak H14.md Bütçe: LightGCN d=64 ölçülen 3.70–3.97 s/epoch, 154–199 epoch (tur4);
# doğrusal ölçek tavanı d=128 ~8 s, d=256 ~16 s × 300 epoch ≈ 40 / 80 dk → ×1.5–1.9 pay. BPR d=64 90–116 s/koşum (tur3).
ZAMAN_KAP = {("bpr", 128): 30.0, ("bpr", 256): 45.0, ("lightgcn", 128): 75.0, ("lightgcn", 256): 120.0}
ZAMAN_KAP_DUMAN = {"bpr": 5.0, "lightgcn": 10.0}


def plan_tur6_kapasite(ad="tur6-kapasite"):
    """H14: <m>-ayarli-d<d> = ebeveyn <m>-ayarli komutu (tur3/tur4: --params-json <arama-<m> en_iyi.json>
    --set valid_metric=Recall@10 --set stopping_step=25; epochs 300 RecBole varsayılanı) + YALNIZ
    --set embedding_size=<d>. m ∈ {bpr, lightgcn}, d ∈ {128, 256}. Referanslar (aynı kuyrukta deterministik tekrar):
    ease-ayarli (tur5 komutu birebir; H14 hedef çizgisi) ve bpr-ayarli (tur3/tur4/tur5 komutu birebir).
    lightgcn-ayarli TEKRARLANMAZ (5 × ~13 dk); ebeveyn = tur4 koşumları (otomatik eşleşme). Test kilidi kapalı."""
    p = Plan(ad)
    yb, e_b = arama_sonucu(p, "bpr")
    yl, e_l = arama_sonucu(p, "lightgcn")
    ye, e_e = arama_sonucu(p, "ease")
    p.kopyala = []  # H14 hiçbir varyantlar/*/secilen_konfig.json kaydını yeniden yazmaz (Tur 3/4/5 kayıtları)
    for m, e in (("bpr", e_b), ("lightgcn", e_l), ("ease", e_e)):
        if e and e.get("varsayilan_ile_ayni"):
            p.eksik.append(f"{m}-ayarli seçilen = varsayılan: H14 ebeveyni/referansı tanımsız → şef")
        if e and "embedding_size" in (e.get("parametreler") or {}):
            p.eksik.append(f"arama-{m} en_iyi.json embedding_size içeriyor: --set ile çakışır (rakip_kos HATA) → şef")
    prm = {"bpr": yb or "<EKSIK en_iyi.json>", "lightgcn": yl or "<EKSIK en_iyi.json>"}
    ye = ye or "<EKSIK en_iyi.json>"
    for m in KAP_MODEL:
        for d in KAP_D:
            p.ekle(1, f"{m}-ayarli-d{d}-kisa", "2020", "H14", f"{m}-ayarli",
                   rk(m, 2020, [R10, SABIR, "epochs=3", f"embedding_size={d}"], prm[m]), ZAMAN_KAP_DUMAN[m], K_KISA,
                   f"duman H14: {MODEL[m]}-ayarli + embedding_size={d}, epochs=3 (beklenen n_param {N_SATIR_SUTUN * d}; epoch suresi kapisi 16 s)")
    for asama, seeds in ((2, A2), (3, A3)):
        for s in seeds:
            # ucuzdan pahalıya: erken hata en ucuz satırda yakalanır
            p.ekle(asama, "ease-ayarli", s, None, "ease-ayarli", rk("ease", s, [R10, SABIR, "epochs=300"], ye),
                   ZAMAN_AYARLI["ease"], K_KISA,
                   "referans kol: ease-ayarli deterministik tekrar (tur5 komutu birebir; H14 hedef cizgisi 0.2419)")
            p.ekle(asama, "bpr-ayarli", s, None, "bpr-ayarli", rk("bpr", s, [R10, SABIR], prm["bpr"]), ZAMAN_AYARLI["bpr"],
                   K_TAM, "referans kol: bpr-ayarli deterministik tekrar (tur3/tur4/tur5 ile bit-bit ayni olmali)")
            for m in KAP_MODEL:
                for d in KAP_D:
                    p.ekle(asama, f"{m}-ayarli-d{d}", s, "H14", f"{m}-ayarli",
                           rk(m, s, [R10, SABIR, f"embedding_size={d}"], prm[m]), ZAMAN_KAP[(m, d)], K_TAM,
                           f"H14: {MODEL[m]}-ayarli, YALNIZ embedding_size 64 -> {d} (secilen hp sabit; ebeveyn {m}-ayarli; yalniz validation)")
    p.notlar.append("H14: --test-kilidi-ac HİÇBİR satırda yok (yalnız doğrulama); n_param = 2627·d varyant başına şef denetimi")
    return p


# ───────────────────────── beklenti uyumu ─────────────────────────
def beklenti_uyumu(p):
    b = WS / "preregistration" / "queues" / f"{p.ad}.beklenti.json"
    if not b.exists():
        if p.ad.startswith(("tur5", "tur6")) and not p.ad.endswith("-arama"):
            # Tur 5/6: kademeli kuyruk beklentisiz YAZILMAZ (ön-kayıt koşumdan önce)
            return [f"{b.name} yok — Tur 5/6 kademeli kuyruğu ön-kayıtsız yazılmaz"], []
        return [], [f"{b.name} yok (kademeli koşulamaz)"] if not p.ad.endswith("-arama") else []
    B = json.loads(b.read_text(encoding="utf-8"))
    hata, uyari = [], []
    asamalar_plan = sorted({s["asama"] for s in p.satirlar})
    asamalar_b = sorted(int(k) for k in B.get("asama", {}))
    if asamalar_plan != asamalar_b:
        hata.append(f"aşama no uyumsuz: plan {asamalar_plan} ≠ beklenti {asamalar_b}")
    for k, tanim in B.get("asama", {}).items():
        sat = [s for s in p.satirlar if s["asama"] == int(k)]
        vs = {s["varyant"] for s in sat}
        for kural in tanim.get("kurallar", []):
            if kural["tur"] == "min_kosum" and len(sat) < kural["n"]:
                uyari.append(f"aşama {k}: {len(sat)} satır < min_kosum {kural['n']}")
            for alan in ("varyant", "referans"):
                if kural.get(alan) and kural[alan] not in vs:
                    (uyari if kural[alan] in p.atlanan else hata).append(
                        f"aşama {k}: kural {kural['tur']} {alan}={kural[alan]} planda yok"
                        + (" (seçilen = varsayılan, ön-kayıtlı atlama)" if kural[alan] in p.atlanan else ""))
    return hata, uyari


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kuyruk", choices=["tur2", "tur3-arama", "tur3", "tur4-arama", "tur4", "tur5-varsayilan",
                                       "tur5-arama", "tur5", "tur5-mv-varsayilan", "tur5-mv-arama", "tur5-mv",
                                       "tur6-kapasite"])
    ap.add_argument("--kuru", action="store_true", help="dry-run: yazmaz, planı ve uyum denetimini basar")
    ap.add_argument("--sahte-arama", action="append", default=[], metavar="MODEL=EN_IYI_JSON",
                    help="YALNIZ --kuru: arama-<model> sonucu yerine bu dosya (doğrulama planı sınaması)")
    a = ap.parse_args()
    if a.sahte_arama and not a.kuru:
        raise SystemExit("HATA: --sahte-arama yalnız --kuru ile (sahte arama sonucu kuyruğa yazılamaz)")
    for s in a.sahte_arama:
        k_, v_ = s.split("=", 1)
        SAHTE_ARAMA[k_.strip()] = v_.strip()
    p = {"tur2": plan_tur2, "tur3": plan_tur3, "tur4": plan_tur4,
         "tur3-arama": lambda: plan_arama("tur3-arama", ("itemknn", "bpr", "neumf")),
         "tur4-arama": lambda: plan_arama("tur4-arama", ("lightgcn",)),
         "tur5-varsayilan": lambda: plan_tur5_varsayilan("tur5-varsayilan", "ease"),
         "tur5-arama": lambda: plan_arama("tur5-arama", ("ease",)),
         "tur5": lambda: plan_tur5_dogrulama("tur5", "ease"),
         "tur5-mv-varsayilan": lambda: plan_tur5_varsayilan("tur5-mv-varsayilan", "multivae"),
         "tur5-mv-arama": lambda: plan_arama("tur5-mv-arama", ("multivae",)),
         "tur5-mv": lambda: plan_tur5_dogrulama("tur5-mv", "multivae"),
         "tur6-kapasite": lambda: plan_tur6_kapasite("tur6-kapasite")}[a.kuyruk]()

    if getattr(p, "kosulmaz", False):
        for n in p.notlar:
            print("NOT:", n)
        return 4
    hata, uyari = beklenti_uyumu(p)
    print(f"# kuyruk {p.ad}: {len(p.satirlar)} satır" + (" (KURU — dosya yazılmaz)" if a.kuru else ""))
    for asama in sorted({s["asama"] for s in p.satirlar}):
        sat = [s for s in p.satirlar if s["asama"] == asama]
        print(f"## aşama {asama} ({len(sat)} satır)")
        for s in sat:
            ek = [x for x in s["komut"][s["komut"].index("{RUN_DIR}") + 1:]]
            print(f"  {s['varyant']:<28} s{s['seed']} {str(s['hipotez']):<5} eb={s['ebeveyn']}  "
                  f"{s['zaman']:g}dk  {' '.join(ek)}")
    for n in p.notlar:
        print("NOT:", n)
    for u in uyari:
        print("UYARI:", u)
    for h in hata:
        print("UYUMSUZ:", h)
    for e in p.eksik:
        print("EKSİK:", e)
    if p.satirlar:
        s = p.satirlar[-1]
        print("örnek ekle komutu:", " ".join(ekle_komutu(p.ad, s)[:12]), "... --", " ".join(s["komut"][:4]), "...")
    if p.eksik:
        print(f"SONUÇ: {len(p.eksik)} eksik → satır YAZILMADI (rc=2)")
        return 2
    if hata:
        print("SONUÇ: beklenti uyumsuz → satır YAZILMADI (rc=5)")
        return 5
    if a.kuru:
        for kaynak, hedef, r in p.kopyala:
            print(f"(kuru) kopyalanacak: {kaynak} → {hedef}")
        print("SONUÇ: plan geçerli (kuru)")
        return 0
    jsonl = WS / "preregistration" / "queues" / f"{p.ad}.jsonl"
    if jsonl.exists() or (WS / "runs" / "kuyruklar" / f"{p.ad}.KUYRUK.done").exists():
        print(f"HATA: {jsonl.name} ya da KUYRUK.done zaten var — yeni ad (<ad>-v2) gerekir")
        return 3
    for kaynak, hedef, r in p.kopyala:
        hedef.parent.mkdir(parents=True, exist_ok=True)
        e = json.loads(kaynak.read_text(encoding="utf-8"))
        e["_kaynak"] = {"run_id": r, "dosya": kaynak.as_posix()}
        hedef.write_text(json.dumps(e, ensure_ascii=False, indent=2), encoding="utf-8")
    for s in p.satirlar:
        r = subprocess.run(ekle_komutu(p.ad, s) + ["--"] + s["komut"], capture_output=True, text=True,
                           encoding="utf-8")
        if r.returncode != 0:
            print("HATA: ekle başarısız:", r.stdout, r.stderr)
            return 1
    print(f"SONUÇ: {len(p.satirlar)} satır yazıldı → {jsonl}")
    return 0


def ekle_komutu(ad, s):
    k = [PY, (SK / "kuyruk.py").as_posix(), "--kok", WS.as_posix(), "ekle", ad, "--varyant", s["varyant"],
         "--seed", s["seed"], "--etiket", s["etiket"], "--asama", str(s["asama"]),
         "--zaman-siniri-dk", str(s["zaman"]), "--kural", json.dumps(s["kural"], separators=(",", ":"))]
    if s["hipotez"]:
        k += ["--hipotez", s["hipotez"]]
    if s["ebeveyn"]:
        k += ["--ebeveyn", s["ebeveyn"]]
    return k


if __name__ == "__main__":
    sys.exit(main())
