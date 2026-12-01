# -*- coding: utf-8 -*-
"""K6 (Faz 2, 2026-10-13) Tur 5 kanıt ekleri — build_evidence.py §(k) tarafından `uret(globals(), HAKEM1)` ile çağrılır.

Yeni koşum/eğitim YOK. Okunanlar: DWS runs/*/{.done, config.json, en_iyi.json, per_user_valid.csv, preds_valid_top10.csv},
data/splits/*.json ('test' anahtarı okunur okunmaz silinir; test etiketine bakılmaz), kuyruk/k5b-test.jsonl,
hipotezler/H11.md, H12.md, orkestrasyon_durumu.md. Eski kayıtlar yalnız OKUNUR (değiştirilmez).

Yeni kayıtlar:
  V.{ease,multivae}.*, A.{ease,multivae}_ayarli.*        Tur 5 tohum kayıtları (seed_kayitlari / alt_grup_kaydet ile, eski şemayla aynı)
  AR.{ease,multivae}.*, KS.multivae.*                     arama en_iyi.json (seçilen hp, deneme / benzersiz / kesik), λ eğrisi, etkin β
  S5.det.*                                                Tur 5 kuyruklarındaki BPR çapraz referanslarının defter koşumlarıyla bit-bit eşleşmesi
  A5.esl.*, V5.esl.*, EK.eksen_farki.{ease,multivae}.*    eşleştirilmiş karşılaştırmalar (doğrulama)
  ST.<base>.<m>.{ga95,tost_0008,p_holm_v2,p_holm_tur5}    %95 GA, TOST ±0.008, Holm v2 (ana 22 + H11/H12 4'er = 30 test); ST.aile.{v2,tur5}
  H.H11.*, H.H12.*                                        kart ön-kayıtları (aralık, tavan, varsayılan eksen aralığı) ve kararlar
  TE2.*, TE.bprref.*                                      test İKİNCİ açılışı (k5b-test, yalnız ease-ayarli) + ilk açılış koşumlarından ayarlı-BPR referanslı test farkları
  KR5.*                                                   popülerlik/aktivite kırılımı (hata_analizi.py tanımları birebir; bpr-ayarli için tur3-kirilim-seed.csv ile assert)
  C.*, X.elenen.*, X5.duman.elenen                        maliyet, elenen / duman koşumlar
Duman filtresi (şef, 2026-10-12): override metninde regex `"epochs": 3[,}]` (alt dize DEĞİL; `"epochs": 300` ELENMEZ).
"""
import csv
import glob
import hashlib
import json
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

DUMAN_RE = re.compile(r'"epochs": 3[,}]')
ESIK = 0.008
N_ITEM = 1682  # gerçek katalog (PAD hariç), data_manifest; hata_analizi.py ile aynı
K = 10
VALID_ALAN = ["valid_recall@10", "valid_ndcg@10", "valid_mrr@10", "valid_hit@10", "valid_precision@10", "best_epoch", "epoch_sayisi"]
TEST_METR = ["test_recall@10", "test_ndcg@10", "test_mrr@10", "test_hit@10"]
RN = ["valid_recall@10", "valid_ndcg@10"]


def uret(g, h1):
    rec, rel, DWS, MWS = g["rec"], g["rel"], g["DWS"], g["MWS"]
    SEEDS, KISA, MODEL_AD = g["SEEDS"], g["KISA"], g["MODEL_AD"]
    done, mget, r6, sig = g["done"], g["mget"], g["r6"], g["sig"]
    METR, DET_ALAN = g["METR"], g["DET_ALAN"]
    T1, T3, ARAMA, ELENEN, KAYIT = g["T1_BEKLENEN"], g["T3"], g["ARAMA"], g["ELENEN"], g["KAYIT"]
    holm, ga, tost, pt, satir_bul = h1["holm"], h1["ga"], h1["tost"], h1["pt"], h1["satir_bul"]
    ev = lambda i: next(k for k in KAYIT if k["id"] == i)
    srcs = lambda runs, f=".done": ";".join(rel(DWS / "runs" / r / f) for r in runs)
    cfg = lambda r: json.loads((DWS / "runs" / r / "config.json").read_text(encoding="utf-8"))
    md5 = lambda r, f: hashlib.md5((DWS / "runs" / r / f).read_bytes()).hexdigest()
    elenen_once = set(ELENEN)
    KISA.update({"ease-varsayilan": "ease", "ease-ayarli": "ease_ayarli", "multivae-varsayilan": "multivae", "multivae-ayarli": "multivae_ayarli"})
    MODEL_AD.update({"ease-varsayilan": "EASE", "ease-ayarli": "EASE (ayarli)", "multivae-varsayilan": "MultiVAE", "multivae-ayarli": "MultiVAE (ayarli)"})
    DUMAN = {}

    # ------------------------------------------------------------ koşum seçimi (Tur 5): rc=0 + metrics.json + duman değil; birden çoksa bit-bit aynı
    def gecerli5(var, seed):
        out = []
        for a in sorted(glob.glob(str(DWS / "runs" / f"*_{var}_s{seed}"))):
            d = Path(a)
            if not d.is_dir() or d.name.split("_", 1)[1] != f"{var}_s{seed}":
                continue
            if d.name[:13] >= "20261014-2200":  # H14 kapasite kuyruğunun (tur6-*) referans tekrarları; h14_ekler.py'de ayrı işlenir
                ELENEN.setdefault(d.name, "H14 tur6 referans tekrari (h14_ekler.py)"); continue
            if not (d / ".done").exists():
                ELENEN.setdefault(d.name, "damgasiz (.done yok)"); continue
            dn = json.loads((d / ".done").read_text(encoding="utf-8"))
            if int(dn.get("rc", 1)) != 0 or not (d / "metrics.json").exists():
                ELENEN.setdefault(d.name, f"rc={dn.get('rc')}"); continue
            mt = dn["metrics"]
            if DUMAN_RE.search(mt.get("override") or ""):
                DUMAN[d.name] = mt.get("override"); continue
            out.append((d.name, mt))
        return out

    def tek5(var, seed):
        gl = gecerli5(var, seed)
        assert gl, (var, seed, "gecerli kosum yok")
        ref = gl[-1][1]
        for ad, mt in gl[:-1]:
            assert all(mt[k] == ref[k] for k in DET_ALAN), f"{var} s{seed}: {ad} ile {gl[-1][0]} bit-bit ayni degil"
        return gl[-1][0]

    # duman kısa kolları (ayrı varyant adları) da filtreye sokulur -> X5.duman.elenen (izlenebilirlik)
    for v in ["ease-varsayilan-kisa", "ease-ayarli-kisa", "multivae-varsayilan-kisa", "multivae-ayarli-kisa"]:
        assert not gecerli5(v, 2020), v  # kısa kollar override epochs=3 -> duman
    T5 = {}
    KUY = {"ease-varsayilan": "tur5-varsayilan", "ease-ayarli": "tur5", "multivae-varsayilan": "tur5-mv-varsayilan", "multivae-ayarli": "tur5-mv"}
    for var in ["ease-varsayilan", "ease-ayarli", "multivae-varsayilan", "multivae-ayarli"]:
        runs = [tek5(var, s) for s in SEEDS]
        for s, r in zip(SEEDS, runs):
            c = cfg(r); m = done(r)["metrics"]
            assert c["kuyruk"] == KUY[var] and int(c["seed"]) == s and int(m["seed"]) == s and int(m["split_eslesti"]) == 1 and int(m["kopru_tutarli"]) == 1, r
            assert m["model"] == ("EASE" if var.startswith("ease") else "MultiVAE") and m["konfig"] == "varsayilan.yaml", r
            assert not any(k.startswith("test_") for k in m), r  # doğrulama koşumu: test metriği yok
        T5[var] = runs

    # ------------------------------------------------------------ (1) tohum kayıtları
    _mv = T5["multivae-varsayilan"]
    _be = [int(done(r)["metrics"]["best_epoch"]) for r in _mv]
    _plato = [s for s, b in zip(SEEDS, _be) if b < 30]
    MV_UYARI = (None if not _plato else
                f"Bimodal tohum dagilimi: tohum {', '.join(map(str, _plato))} en iyi epoch "
                f"{', '.join(str(b) for s, b in zip(SEEDS, _be) if s in _plato)} (varsayilan sabir 10 ile erken plato; tahlil-tur1 §4 tanimi best_epoch<30). "
                "Ort+-std dagilimi gizler; tohum basina raporla. H12 karti bunu onceden 'raporlanir, oldurme degil' diye kaydetti. "
                "Ayrica RecBole 1.2.1 MultiVAE'yi UserDataLoader'a baglar: n_train_batch=1 (epoch basina tek guncelleme; C.multivae.n_train_batch).")
    g["seed_kayitlari"]("V", "ease-varsayilan", T5["ease-varsayilan"], "varsayilan (Tur 5, H11)", "kuyruk tur5-varsayilan")
    g["seed_kayitlari"]("A", "ease-ayarli", T5["ease-ayarli"], "ayarli eksen (Tur 5, H11)", "kuyruk tur5")
    g["seed_kayitlari"]("V", "multivae-varsayilan", T5["multivae-varsayilan"], "varsayilan (Tur 5, H12)", "kuyruk tur5-mv-varsayilan", uyari=MV_UYARI)
    g["seed_kayitlari"]("A", "multivae-ayarli", T5["multivae-ayarli"], "ayarli eksen (Tur 5, H12)", "kuyruk tur5-mv")
    for var, onek, eks in [("ease-varsayilan", "V", "varsayilan (Tur 5, H11)"), ("ease-ayarli", "A", "ayarli eksen (Tur 5, H11)"),
                           ("multivae-varsayilan", "V", "varsayilan (Tur 5, H12)"), ("multivae-ayarli", "A", "ayarli eksen (Tur 5, H12)")]:
        g["alt_grup_kaydet"](onek, var, T5[var], eks)
    # EASE kapalı form: erken durdurma / seçim ölçütü / sabır etkisiz (H11 protokol notu): duman eşdeğerlik koşumu bit-bit aynı
    fg = {"varsayilan": "20261012-141137_fg-duman-ease-varsayilan_s2020", "esdeger": "20261012-141248_fg-esdeger-ease-r10-s25-l250_s2020",
          "determinizm": "20261012-141235_fg-determinizm-ease-varsayilan_s2020", "l500": "20261012-141309_fg-duman-ease-ayarli-kisa-l500_s2020"}
    fm = {k: done(v)["metrics"] for k, v in fg.items()}
    assert all(int(done(v)["rc"]) == 0 for v in fg.values())
    es_fark = max(abs(float(fm["esdeger"][k]) - float(fm["varsayilan"][k])) for k in DET_ALAN)
    det_fark = max(abs(float(fm["determinizm"][k]) - float(fm["varsayilan"][k])) for k in DET_ALAN)
    pu_ayni = md5(fg["esdeger"], "per_user_valid.csv") == md5(fg["varsayilan"], "per_user_valid.csv") == md5(fg["determinizm"], "per_user_valid.csv")
    # tur5-varsayilan s2020 = fg-duman ile aynı komut -> aynı değer
    assert all(fm["varsayilan"][k] == done(T5["ease-varsayilan"][0])["metrics"][k] for k in DET_ALAN)
    rec("S5.ease.protokol_esdegerligi", "max_mutlak_fark_valid_metrikleri", "EASE (varsayilan vs valid_metric=Recall@10, sabir 25, epochs 300, lambda 250)",
        float(es_fark), "", srcs([fg["varsayilan"], fg["esdeger"]]), f"metrics.{{{','.join(DET_ALAN)}}}", per_user_md5_ayni=pu_ayni, run_ids=[fg["varsayilan"], fg["esdeger"]],
        determinizm_max_fark=float(det_fark), determinizm_run=fg["determinizm"], eksen="Tur 5 duman (H11 protokol notu)", seed=2020,
        aciklama="EASE kapali formludur (TraditionalTrainer, tek gecis): secim olcutu, sabir ve epoch tavani etkisiz; iki eksen arasindaki tek fark lambda (250 <-> secilen)")
    rec("S5.ease.lambda_modele_ulasiyor", "valid_recall@10_farki_lambda500_eksi_lambda250", "EASE (duman, s2020)",
        r6(float(fm["l500"]["valid_recall@10"]) - float(fm["varsayilan"]["valid_recall@10"])), "", srcs([fg["l500"], fg["varsayilan"]]),
        "metrics.valid_recall@10 (lambda 500) - (lambda 250)", lambda500=fm["l500"]["valid_recall@10"], lambda250=fm["varsayilan"]["valid_recall@10"],
        override_l500=fm["l500"]["override"], run_ids=[fg["l500"], fg["varsayilan"]], seed=2020, eksen="Tur 5 duman (mekanizma baglanti olcumu)",
        aciklama="beklenti-ihlali.md: ayar kazanci ~0 iken mekanizmanin devrede oldugunun olcumu (lambda RecBole modeline ulasiyor; sonuc degisiyor)")

    # ------------------------------------------------------------ (2) aramalar: en_iyi.json
    for mod, ad in [("ease", "EASE"), ("multivae", "MultiVAE")]:
        assert g["arama_kaydet"](mod, ad), mod
    g["ayarli_baglanti_dogrula"]("ease", T5["ease-ayarli"])
    g["ayarli_baglanti_dogrula"]("multivae", T5["multivae-ayarli"])
    for mod in ["ease", "multivae"]:
        run, ej, _ = ARAMA[mod]
        assert ej["protokol_sha256"] == "95a51a004c0f9124" and ej["gerceklesen_deneme"] == 20 == ej["max_evals"] and not any("test_" in k for k in ej), mod
    run_e, ej_e, _ = ARAMA["ease"]
    src_e = rel(DWS / "runs" / run_e / "en_iyi.json")
    kw_ar = dict(eksen="ayarli eksen arama (seed 2019 bolmesi)", veri_seti="ml-100k (seed-2019 bolmesi)")
    L = sorted(ej_e["deneme_listesi"], key=lambda x: x["hp"]["reg_weight"])
    rec("AR.ease.lambda_egrisi", "arama_denemeleri_lambda_ve_s2019_valid_recall@10", "EASE", [[r6(x["hp"]["reg_weight"]), x["valid_recall@10"]] for x in L], "",
        src_e, "deneme_listesi[*].{hp.reg_weight, valid_recall@10}, lambda'ya gore sirali (20 deneme)", deneme_no=[x["deneme_no"] for x in L],
        en_iyi=[r6(ej_e["parametreler"]["reg_weight"]), ej_e["s2019_valid_recall@10"]], run_ids=[run_e],
        aralik_150_650_skor=[min(x["valid_recall@10"] for x in L if 150 <= x["hp"]["reg_weight"] <= 650), max(x["valid_recall@10"] for x in L if 150 <= x["hp"]["reg_weight"] <= 650)],
        aciklama="tek boyutlu arama egrisinin tam raporu (H11 ikincil olcutu); uzay loguniform(0, 9.21034) = lambda in [1, 1e4]", **kw_ar)
    lam = ej_e["parametreler"]["reg_weight"]
    rec("AR.ease.uc_secim", "secilen_lambda_uzay_ucunda_mi", "EASE", bool(lam < 2 or lam > 5000), "", src_e, "parametreler.reg_weight vs H11 'uc secim' esigi (lambda<2 ya da >5000)",
        secilen=r6(lam), varsayilan=ej_e["varsayilan_parametreler"]["reg_weight"], oran_varsayilana=r6(lam / ej_e["varsayilan_parametreler"]["reg_weight"]), run_ids=[run_e],
        turetilmis="karsilastirma; oran = secilen / varsayilan", **kw_ar)
    run_m, ej_m, _ = ARAMA["multivae"]
    src_m = rel(DWS / "runs" / run_m / "en_iyi.json")
    Lm = ej_m["deneme_listesi"]; tav = ej_m["epoch_tavani"]
    eb = next(x for x in Lm if x["deneme_no"] == ej_m["en_iyi_deneme_no"])
    v1 = [x["deneme_no"] for x in Lm if x["epoch_sayisi"] == tav and x["best_epoch"] >= tav - 10]
    v2 = [x["deneme_no"] for x in Lm if x["epoch_sayisi"] == tav and x["best_epoch"] >= tav - 25]
    tam = [x["deneme_no"] for x in Lm if x["epoch_sayisi"] == tav]
    assert len(v1) == ej_m["kesik_deneme"] and v1 == [x["deneme_no"] for x in Lm if x.get("kesik")]
    for ad_, lst, kural in [("kesik_v1", v1, f"epoch_sayisi == {tav} ve best_epoch >= {tav - 10} (arama_kos.py, v1)"),
                            ("kesik_v2tutarli", v2, f"epoch_sayisi == {tav} ve best_epoch >= {tav - 25} (sabir 25 ile tutarli esik)")]:
        rec(f"KS.multivae.{ad_}", "kesik_deneme_sayisi", "arama-multivae", len(lst), "deneme", src_m, f"deneme_listesi[{kural}]", deneme_no=lst, oran=r6(len(lst) / len(Lm)),
            arama_kesik=(len(lst) / len(Lm) > 0.5), n_deneme=len(Lm), kural=kural, run_ids=[run_m],
            esik_kaynagi="H12.md Oldurme kurali: kesik > %50 -> 'arama kesik' sinirliligi", **kw_ar)
    rec("KS.multivae.sabir_tetiklenmeyen", "epoch_tavaninda_biten_deneme_sayisi", "arama-multivae", len(tam), "deneme", src_m, f"deneme_listesi[epoch_sayisi == {tav}]",
        deneme_no=tam, best_epoch=[x["best_epoch"] for x in Lm if x["deneme_no"] in tam], valid_recall_s2019=[x["valid_recall@10"] for x in Lm if x["deneme_no"] in tam],
        run_ids=[run_m], **kw_ar)
    rec("AR.multivae.secilen_deneme_sansurlu", "secilen_deneme_epoch_tavaninda_mi", "MultiVAE", bool(eb["epoch_sayisi"] == tav), "", src_m,
        f"deneme_listesi[deneme_no={eb['deneme_no']}].{{epoch_sayisi,best_epoch,kesik}}", epoch_sayisi=eb["epoch_sayisi"], best_epoch=eb["best_epoch"], kesik=eb["kesik"],
        run_ids=[run_m], uyari=(None if eb["epoch_sayisi"] != tav else
                                f"secilen deneme (d{eb['deneme_no']:02d}) {tav} epoch tavaninda bitti (best_epoch {eb['best_epoch']}; kesik): skoru alt sinirdir; "
                                "dogrulama kosumlari epochs 300 ile yeniden egitir (A.multivae_ayarli.best_epoch.s*)"), **kw_ar)
    cap = ej_m["parametreler"]["anneal_cap"]
    rec("AR.multivae.etkin_beta", "etkin_kl_agirligi_beta_ust_siniri", "MultiVAE (ayarli)", float(min(cap, 300 / 200000)), "", src_m,
        "parametreler.anneal_cap; beta = min(anneal_cap, guncelleme / total_anneal_steps), total_anneal_steps 200000, epoch basina 1 guncelleme, en cok 300 epoch",
        anneal_cap=cap, varsayilan_anneal_cap=ej_m["varsayilan_parametreler"]["anneal_cap"], run_ids=[run_m],
        turetilmis="min(anneal_cap, 300/200000)", aciklama="secilen anneal_cap 0 -> KL terimi yok (VAE fiilen DAE); varsayilan 0.2 ile de beta <= 0.0015 (H12.md Sonuc)", **kw_ar)
    # ortak üreteç tohumu: rastgele aşama (d01–d10) öğrenme oranları öteki aramalarla aynı mı
    lr_m = [x["hp"]["learning_rate"] for x in sorted(Lm, key=lambda x: x["deneme_no"])[:10]]
    ayni = {}
    for mod in ["bpr", "neumf", "lightgcn"]:
        lo = [x["hp"]["learning_rate"] for x in sorted(ARAMA[mod][1]["deneme_listesi"], key=lambda x: x["deneme_no"])[:10]]
        ayni[mod] = int(sum(a == b for a, b in zip(lr_m, lo)))
    rec("AR.multivae.ortak_rastgele_asama_lr", "rastgele_asamada_ayni_ogrenme_orani_sayisi", "arama-multivae", ayni, "deneme", src_m + ";" + ";".join(rel(DWS / "runs" / ARAMA[m][0] / "en_iyi.json") for m in ayni),
        "deneme_listesi[d01..d10].hp.learning_rate == arama-{bpr,neumf,lightgcn} d01..d10", secilen_lr=ej_m["parametreler"]["learning_rate"],
        neumf_secilen_lr=ARAMA["neumf"][1]["parametreler"]["learning_rate"], run_ids=[run_m] + [ARAMA[m][0] for m in ayni],
        aciklama="ortak rstate default_rng(2019): ayni sira, ayni loguniform aralik -> rastgele asamada ayni ogrenme oranlari (yontem.tex 'Gerceklesen aramalar' ile ayni olgu)", **kw_ar)

    # ------------------------------------------------------------ (3) BPR çapraz referansları (Tur 5 kuyrukları) — defter koşumlarıyla bit-bit
    def tur5_ref(var, kuyruklar):
        out = {}
        for s in SEEDS:
            lst = []
            for a in sorted(glob.glob(str(DWS / "runs" / f"*_{var}_s{s}"))):
                d = Path(a)
                if d.name.split("_", 1)[1] != f"{var}_s{s}" or not (d / "config.json").exists():
                    continue
                if cfg(d.name).get("kuyruk") in kuyruklar:
                    assert int(done(d.name)["rc"]) == 0, d.name
                    lst.append(d.name)
            out[s] = lst
        return out
    for var, kuy, defter in [("bpr-ayarli", ("tur5", "tur5-mv"), T3["bpr-ayarli"][1]), ("bpr-varsayilan", ("tur5-varsayilan", "tur5-mv-varsayilan"), T1["bpr-varsayilan"])]:
        refs = tur5_ref(var, kuy)
        n_ok, tum, md5ok = 0, [], True
        for s, dr in zip(SEEDS, defter):
            assert len(refs[s]) == 2, (var, s, refs[s])
            dm = done(dr)["metrics"]
            for r in refs[s]:
                rm = done(r)["metrics"]
                assert all(rm[k] == dm[k] for k in DET_ALAN + ["override", "split_parmak_izi"]), f"{r} defter kosumu {dr} ile bit-bit ayni degil"
                md5ok &= md5(r, "per_user_valid.csv") == md5(dr, "per_user_valid.csv") and md5(r, "preds_valid_top10.csv") == md5(dr, "preds_valid_top10.csv")
                tum.append(r)
            n_ok += 1
            rec(f"S5.det.{KISA[var]}.capraz_referans_tur5.s{s}", "tur5_capraz_referans_max_fark", MODEL_AD[var], 0.0, "", srcs([dr] + refs[s]),
                "metrics.{valid_recall,ndcg,mrr,hit@10, best_epoch, epoch_sayisi, override, split_parmak_izi} == defter kosumu (assert)", seed=s,
                run_ids=[dr] + refs[s], defter_kosumu=dr, kuyruklar=[cfg(r)["kuyruk"] for r in refs[s]], eksen="determinizm (Tur 5 capraz referans)")
        rec(f"S5.det.{KISA[var]}.capraz_referans_tur5", "tur5_capraz_referans_bit_bit_ayni_seed_sayisi", MODEL_AD[var], n_ok, "seed", srcs(tum),
            f"kuyruklar {', '.join(kuy)}: her tohumda 2 tekrar, metrics (6 alan + override + split) bit-bit esit (assert) + per_user_valid/preds_valid_top10 md5",
            n=5, n_kosum=len(tum), per_user_ve_preds_md5_ayni=bool(md5ok), run_ids=list(defter) + tum, eksen="determinizm (Tur 5 capraz referans)",
            aciklama="Tur 5 kartlarinin ebeveyn/referans kollari; defter kayitlari (A.bpr_ayarli.* / V.bpr.*) bu kosumlarla ozdes")
    # kart ebeveynleri (config.json 'ebeveyn') defter koşumlarıyla aynı mı
    for var, ref in [("ease-ayarli", "bpr-ayarli"), ("multivae-ayarli", "bpr-ayarli"), ("ease-varsayilan", "bpr-varsayilan"), ("multivae-varsayilan", "bpr-varsayilan")]:
        dft = T3["bpr-ayarli"][1] if ref == "bpr-ayarli" else T1["bpr-varsayilan"]
        for r, d_ in zip(T5[var], dft):
            p = cfg(r)["ebeveyn"]
            assert all(done(p)["metrics"][k] == done(d_)["metrics"][k] for k in DET_ALAN), (r, p, d_)

    # ------------------------------------------------------------ (4) eşleştirilmiş karşılaştırmalar (doğrulama)
    R = {f"{m}-varsayilan": T1[f"{m}-varsayilan"] for m in ["bpr", "itemknn", "neumf", "lightgcn"]}
    R.update({f"{m}-ayarli": T3[f"{m}-ayarli"][1] for m in ["bpr", "itemknn", "neumf", "lightgcn"]})
    R.update(T5)
    AG = [f"alt_grup.valid_recall@10_aktivite_{x}" for x in ("dusuk", "orta", "yuksek")]
    EF_UYARI = None
    _d = np.round(np.array([mget(a, "valid_recall@10") for a in T5["ease-ayarli"]]) - np.array([mget(b, "valid_recall@10") for b in T5["ease-varsayilan"]]), 6)
    if abs(_d.mean()) < ESIK:
        EF_UYARI = (f"Beklenti-ihlali katalogu 'ayarlanmis yapilandirma ayarlanmamistan iyi degil' tetiklenir (Delta R@10 {_d.mean():+.5f}). "
                    "Mekanizma devrede (olculdu): lambda modele ulasiyor (S5.ease.lambda_modele_ulasiyor: lambda 500 vs 250 sonucu degistiriyor) ve arama egrisi "
                    "lambda'ya duyarli (AR.ease.lambda_egrisi: lambda~1 -> 0.16, lambda~300 -> 0.257); secilen lambda 309 varsayilan 250'ye komsu, egri bu bolgede duz. "
                    "Ariza degil: 'ayar duyarsizligi' bulgusu (H11 ablasyon plani (i) bu kolu onceden ongordu).")
    KARS = [
        ("A5.esl.ease_ayarli_eksi_bpr_ayarli", "ease-ayarli", "bpr-ayarli", "ayarli eksen (Tur 5, H11 kart testi)", METR + AG, "H11"),
        ("A5.esl.multivae_ayarli_eksi_bpr_ayarli", "multivae-ayarli", "bpr-ayarli", "ayarli eksen (Tur 5, H12 kart testi)", METR + AG, "H12"),
        ("V5.esl.ease_eksi_bpr", "ease-varsayilan", "bpr-varsayilan", "varsayilan eksen (Tur 5, H11 eslik eden kol)", METR, None),
        ("V5.esl.multivae_eksi_bpr", "multivae-varsayilan", "bpr-varsayilan", "varsayilan eksen (Tur 5, H12 eslik eden kol)", METR, None),
        ("A5.esl.ease_ayarli_eksi_lightgcn_ayarli", "ease-ayarli", "lightgcn-ayarli", "ayarli eksen, modeller arasi (Tur 5)", METR + AG, None),
        ("A5.esl.ease_ayarli_eksi_multivae_ayarli", "ease-ayarli", "multivae-ayarli", "ayarli eksen, modeller arasi (Tur 5)", RN, None),
        ("A5.esl.ease_ayarli_eksi_itemknn_ayarli", "ease-ayarli", "itemknn-ayarli", "ayarli eksen, modeller arasi (Tur 5)", RN, None),
        ("A5.esl.ease_ayarli_eksi_neumf_ayarli", "ease-ayarli", "neumf-ayarli", "ayarli eksen, modeller arasi (Tur 5)", RN, None),
        ("A5.esl.itemknn_ayarli_eksi_bpr_ayarli", "itemknn-ayarli", "bpr-ayarli", "ayarli eksen ici (referans: ayarli BPR, ana tablo)", RN, None),
        ("A5.esl.neumf_ayarli_eksi_bpr_ayarli", "neumf-ayarli", "bpr-ayarli", "ayarli eksen ici (referans: ayarli BPR, ana tablo)", RN, None),
        ("V5.esl.ease_eksi_itemknn", "ease-varsayilan", "itemknn-varsayilan", "varsayilan eksen, modeller arasi (Tur 5)", RN, None),
        ("V5.esl.ease_eksi_neumf", "ease-varsayilan", "neumf-varsayilan", "varsayilan eksen, modeller arasi (Tur 5)", RN, None),
        ("V5.esl.ease_eksi_lightgcn", "ease-varsayilan", "lightgcn-varsayilan", "varsayilan eksen, modeller arasi (Tur 5)", RN, None),
        ("V5.esl.ease_eksi_multivae", "ease-varsayilan", "multivae-varsayilan", "varsayilan eksen, modeller arasi (Tur 5)", RN, None),
        ("EK.eksen_farki.ease", "ease-ayarli", "ease-varsayilan", "eksen farki (ayarli - varsayilan, ayni model; EASE ayar kazanci)", RN, None),
        ("EK.eksen_farki.multivae", "multivae-ayarli", "multivae-varsayilan", "eksen farki (ayarli - varsayilan, ayni model)", RN, None),
    ]
    CMP5, D5 = {}, {}
    for base, c, r_, eks, mets, kart in KARS:
        ad = f"{MODEL_AD[c]} - {MODEL_AD[r_]}"
        not_ = None
        if base.startswith("EK.eksen_farki"):
            not_ = "ayarli eksen = secim olcutu R@10 + sabir 25 + secilen hp; varsayilan eksen = MRR@10 + sabir 10 + RecBole varsayilani" + \
                   ("; EASE'te secim olcutu ve sabir etkisiz (kapali form, S5.ease.protokol_esdegerligi) -> tek fark lambda 250 -> secilen" if "ease" in base else "")
        out = g["esles_kaydet"](base, ad, R[c], R[r_], eks, metrikler=mets, uyari=(EF_UYARI if base == "EK.eksen_farki.ease" else None), not_=not_)
        CMP5[base] = (R[c], R[r_], ad, eks)
        for m in RN:
            D5[(base, m.replace("valid_", ""))] = out[m][2]
    # çapraz denetim: ayarlı LightGCN − BPR mevcut kayıtla aynı dizi (ana tablo bu kaydı kullanır)
    _l = np.round(np.array([mget(a, "valid_recall@10") for a in R["lightgcn-ayarli"]]) - np.array([mget(b, "valid_recall@10") for b in R["bpr-ayarli"]]), 6)
    assert abs(_l.mean() - ev("A.esl.lightgcn_ayarli_eksi_bpr_ayarli.recall@10.fark")["deger"]) < 2e-6
    # A5 itemknn/neumf − bpr = − (A.esl.bpr_ayarli_eksi_{itemknn,neumf}_ayarli)
    for k in ["itemknn", "neumf"]:
        for km in ["recall@10", "ndcg@10"]:
            assert abs(ev(f"A5.esl.{k}_ayarli_eksi_bpr_ayarli.{km}.fark")["deger"] + ev(f"A.esl.bpr_ayarli_eksi_{k}_ayarli.{km}.fark")["deger"]) < 2e-6, (k, km)
    # GA (+ TOST) — hakem1 ile aynı tanım
    TOST5 = {("A5.esl.ease_ayarli_eksi_bpr_ayarli", m) for m in ["recall@10", "ndcg@10"]} | {("A5.esl.multivae_ayarli_eksi_bpr_ayarli", m) for m in ["recall@10", "ndcg@10"]} | \
            {("V5.esl.ease_eksi_bpr", m) for m in ["recall@10", "ndcg@10"]} | {("V5.esl.multivae_eksi_bpr", m) for m in ["recall@10", "ndcg@10"]} | \
            {("A5.esl.ease_ayarli_eksi_lightgcn_ayarli", m) for m in ["recall@10", "ndcg@10"]} | {("EK.eksen_farki.ease", m) for m in ["recall@10", "ndcg@10"]}
    for (base, m), d in sorted(D5.items()):
        c, e_, ad, eks = CMP5[base]
        lo, hi, se = ga(d)
        f, p = ev(f"{base}.{m}.fark"), ev(f"{base}.{m}.p_t")
        assert abs(d.mean() - f["deger"]) < 2e-6
        pp = pt(d); assert (pp is None and p["deger"] is None) or abs(pp - p["deger"]) <= 2e-3 * max(p["deger"], 1e-4) + 1e-9, (base, m)
        rec(f"ST.{base}.{m}.ga95", f"esl_fark_ga95_{m}", ad, [r6(lo), r6(hi)], "", srcs(list(c) + list(e_)), f"metrics.valid_{m}: cocuk - referans (ayni tohum), n=5",
            ort=r6(d.mean()), se=r6(se), df=4, t_kritik=r6(float(stats.t.ppf(0.975, 4))), hesap="ort +- t(0.975, df=4) * sd/sqrt(5); fark = kayit .fark ile ayni (assert)",
            kaynak_idler=[f"{base}.{m}.fark", f"{base}.{m}.p_t"], eksen="istatistik (Tur 5)")
        if (base, m) in TOST5:
            tp, pa, pu, t90lo, t90hi = tost(d)
            rec(f"ST.{base}.{m}.tost_0008", f"tost_p_{m}", ad, sig(tp), "", srcs(list(c) + list(e_)), f"metrics.valid_{m}: cocuk - referans (ayni tohum), n=5, esdegerlik siniri +-{ESIK}",
                p_alt=sig(pa), p_ust=sig(pu), ga90=[r6(t90lo), r6(t90hi)], esdeger_005=bool(tp < 0.05), esik=ESIK, ort=r6(d.mean()), df=4,
                esik_kaynagi="H11.md 'Coklu karsilastirma': her test icin TOST +-0.008 raporlanir (on-kayitli raporlama; karar ham p ile)",
                hesap="TOST (Schuirmann): iki tek yonlu t (df=4); p = max(p_alt, p_ust)", kaynak_idler=[f"{base}.{m}.fark"], eksen="istatistik (Tur 5)")

    # ------------------------------------------------------------ (5) Holm v2 (ana 22 + H11/H12 4'er test = 30) ve Tur 5 alt ailesi (8)
    ANA, P5, CMP1 = h1["ANA"], h1["P5"], h1["CMP"]
    assert [f"{b}.{m}" for b, m in ANA] == ev("ST.aile.ana")["uyeler"]
    YENI = [(b, m) for b in ["A5.esl.ease_ayarli_eksi_bpr_ayarli", "V5.esl.ease_eksi_bpr", "A5.esl.multivae_ayarli_eksi_bpr_ayarli", "V5.esl.multivae_eksi_bpr"]
            for m in ["recall@10", "ndcg@10"]]
    V2 = list(ANA) + YENI
    assert len(V2) == len(set(V2)) == 30
    pv = {u: P5[u][2] for u in ANA}
    pv.update({u: pt(D5[u]) for u in YENI})
    adlar = {u: (CMP1[u[0]][2] if u in P5 else CMP5[u[0]][2]) for u in V2}
    KART = dict(h1["KART_ESLEME"]); KART.update({"A5.esl.ease_ayarli_eksi_bpr_ayarli|recall@10": "H11", "A5.esl.multivae_ayarli_eksi_bpr_ayarli|recall@10": "H12"})
    H11MD = (DWS / "preregistration" / "hypotheses" / "H11.md"); h11 = H11MD.read_text(encoding="utf-8").splitlines()
    i_v2 = satir_bul(h11, "**Ana aile v2 (Tur 5):**")
    i_30 = satir_bul(h11, "H11+H12 koşarsa 30")
    for aile, uyeler, tanim in [
            ("v2", V2, "birincil karar ailesi v2 (30 test): ana aile (22, ST.aile.ana) + kosulan her Tur 5 karti icin 4 test: m-ayarli - bpr-ayarli R@10 ve NDCG@10, "
                       "m-varsayilan - bpr-varsayilan R@10 ve NDCG@10 (m = EASE (H11), MultiVAE (H12)); H13 kosulmadi -> testleri aileye girmez"),
            ("tur5", YENI, "bilgi amacli Tur 5 alt ailesi (8 test; H11.md 'yalniz Tur 5 testlerinden olusan alt aile')")]:
        ps = [pv[u] for u in uyeler]
        adj = holm(ps)
        rec(f"ST.aile.{aile}", "holm_ailesi", "-", len(uyeler), "test", "evidence.json (turetilmis);" + rel(H11MD), tanim + f" (on-kayit: H11.md satir {i_v2 + 1}-{i_30 + 1})",
            uyeler=[f"{b}.{m}" for b, m in uyeler], alfa=0.05, hesap="Holm (1979) adim-adim: p_(i) * (m-i+1), kumulatif maksimum, 1 ile kirpilir",
            ret_sayisi=int(sum(a < 0.05 for a in adj)), ham_ret_sayisi=int(sum(p < 0.05 for p in ps)), eksen="istatistik (Tur 5, Holm v2)",
            aciklama="Holm yalniz raporlanir; kart karari ham p ile (H11.md)")
        for (b, m), a, p in zip(uyeler, adj, ps):
            ham = ev(f"{b}.{m}.p_t")["deger"]
            assert abs(sig(p) - ham) <= 2e-3 * max(ham, 1e-4) + 1e-12, (b, m, sig(p), ham)
            rec(f"ST.{b}.{m}.p_holm_{aile}", f"holm_duzeltilmis_p_{m}", adlar[(b, m)], sig(a), "", "evidence.json (turetilmis)",
                f"ST.aile.{aile} uzerinde Holm; ham p = {b}.{m}.p_t", ham_p=ham, aile_boyutu=len(uyeler), anlamli_005=bool(a < 0.05),
                kart=KART.get(f"{b}|{m}"), kaynak_idler=[f"{b}.{m}.p_t", f"ST.aile.{aile}"], eksen="istatistik (Tur 5, Holm v2)")

    # ------------------------------------------------------------ (6) hipotez kartları H11, H12
    num = lambda s_: float(s_.replace("−", "-").replace("+", ""))
    ORK = DWS / "orkestrasyon_durumu.md"; ork = ORK.read_text(encoding="utf-8").splitlines()
    for kart, base, vbase, var in [("H11", "A5.esl.ease_ayarli_eksi_bpr_ayarli", "V5.esl.ease_eksi_bpr", "ease-ayarli"),
                                   ("H12", "A5.esl.multivae_ayarli_eksi_bpr_ayarli", "V5.esl.multivae_eksi_bpr", "multivae-ayarli")]:
        p_ = DWS / "preregistration" / "hypotheses" / f"{kart}.md"; L_ = p_.read_text(encoding="utf-8").splitlines()
        kw_h = dict(eksen="hipotez kartlari (Tur 5)")
        ib = satir_bul(L_, "| Beklenen etki"); it = satir_bul(L_, "| Literatürde görülmemiş")
        mb = re.search(r"\*\*\[([−\-+0-9.]+), ([−\-+0-9.]+)\]\*\*", L_[ib]); assert mb, kart
        mt = re.search(r"\*\*[^*]*?>\s*([+−\-]?[0-9.]+)\*\*", L_[it]); assert mt, kart
        mn = re.search(r"\*\*NDCG@10 Δ\*\* ∈ \[([−\-+0-9.]+), ([−\-+0-9.]+)\]", L_[ib]); assert mn, kart
        ma = re.search(r"\*\*Mutlak valid R@10 > ([0-9.]+)\*\*", L_[it]); assert ma, kart
        iv = satir_bul(L_, "- **Beklenti:** Δ_v")
        mv = re.search(r"Δ_v[^∈]*∈ \[([−\-+0-9.]+), ([−\-+0-9.]+)\]", L_[iv]); assert mv, kart
        lo_, hi_ = num(mb.group(1)), num(mb.group(2))
        olc = ev(f"{base}.recall@10.fark")["deger"]; olc_n = ev(f"{base}.ndcg@10.fark")["deger"]; olc_v = ev(f"{vbase}.recall@10.fark")["deger"]
        mut = ev(f"A.{KISA[var]}.recall@10.ort")["deger"]
        rec(f"H.{kart}.beklenti", "on_kayitli_beklenen_aralik_dR@10", kart, [lo_, hi_], "", rel(p_), f"satir {ib + 1} ('Beklenen etki', ilk kalin aralik)", **kw_h)
        rec(f"H.{kart}.beklenti_ndcg", "on_kayitli_beklenen_aralik_dNDCG@10", kart, [num(mn.group(1)), num(mn.group(2))], "", rel(p_), f"satir {ib + 1} ('NDCG@10 Δ')", **kw_h)
        rec(f"H.{kart}.tavan", "literaturde_gorulmemis_esik_dR@10", kart, num(mt.group(1)), "", rel(p_), f"satir {it + 1} (ilk kalin esik)", mutlak_tavan=float(ma.group(1)), **kw_h)
        rec(f"H.{kart}.beklenti_varsayilan", "on_kayitli_beklenen_aralik_dR@10_varsayilan_eksen", kart, [num(mv.group(1)), num(mv.group(2))], "", rel(p_),
            f"satir {iv + 1} ('Beklenti: Δ_v')", **kw_h)
        rec(f"H.{kart}.aralik_ici", "olculen_delta_on_kayitli_aralikta_mi", kart, bool(lo_ <= olc <= hi_), "", rel(p_) + ";evidence.json",
            f"satir {ib + 1} araligi vs {base}.recall@10.fark", olculen=olc, aralik=[lo_, hi_], tavan_asildi=bool(olc > num(mt.group(1))),
            mutlak_olculen=mut, mutlak_tavan_asildi=bool(mut > float(ma.group(1))),
            ndcg_olculen=olc_n, ndcg_aralik_ici=bool(num(mn.group(1)) <= olc_n <= num(mn.group(2))),
            varsayilan_olculen=olc_v, varsayilan_aralik_ici=bool(num(mv.group(1)) <= olc_v <= num(mv.group(2))),
            kaynak_idler=[f"H.{kart}.beklenti", f"H.{kart}.tavan", f"{base}.recall@10.fark", f"{base}.ndcg@10.fark", f"{vbase}.recall@10.fark", f"A.{KISA[var]}.recall@10.ort"],
            turetilmis="karsilastirma", **kw_h)
        ik = satir_bul(L_, "- Karar:", bas=satir_bul(L_, "## Sonuç"))
        mk = re.search(r"\*\*(.+?)\*\*", L_[ik])
        if mk:
            karar, ksrc, kkon, kuy = mk.group(1).strip(), rel(p_), f"satir {ik + 1} ('Karar:')", None
        else:
            j = satir_bul(ork, f"{kart} MultiVAE **")
            mo = re.search(rf"{kart} MultiVAE \*\*(.+?)\*\*", ork[j]); assert mo, kart
            karar, ksrc, kkon = mo.group(1).strip(), rel(ORK), f"satir {j + 1} ('{kart} MultiVAE **...**', sef)"
            kuy = f"{kart}.md 'Sonuc' bolumu (Arama/Kosumlar/Olculen/Karar) doldurulmamis (satir {ik + 1} bos); karar DWS/orkestrasyon_durumu.md'den alindi"
        kod = "TUT" if karar.upper().startswith("TUT") else ("ÖLDÜR" if karar.upper().startswith("ÖLDÜR") else None)
        assert kod, (kart, karar)
        rec(f"H.{kart}.karar", "kart_karari", kart, kod, "", ksrc, kkon, karar_metni=karar, uyari=kuy, **kw_h)
        # karar kuralının yeniden uygulanması (Δ ≥ 0.008 VE ham p < .05 VE tavan aşılmadı)
        p_h = ev(f"{base}.recall@10.p_t")["deger"]
        kural = bool(olc >= ESIK and p_h < 0.05 and olc <= num(mt.group(1)) and mut <= float(ma.group(1)))
        assert kural == (kod == "TUT"), (kart, olc, p_h, kod)
        rec(f"H.{kart}.karar_kurali_yeniden", "on_kayitli_karar_kurali_saglandi_mi", kart, kural, "", "evidence.json (turetilmis)",
            "Delta >= 0.008 VE ham p < 0.05 VE tavan (Delta ve mutlak) asilmadi", delta=olc, p_t=p_h, kaynak_idler=[f"{base}.recall@10.fark", f"{base}.recall@10.p_t"],
            turetilmis="kural", **kw_h)
    # H11 ikincil yön beklentisi: tohum sd'si ease-ayarli <= bpr-ayarli (kart 'Beklenen etki' son cümlesi)
    sd_e, sd_b = ev("A.ease_ayarli.recall@10.ort")["std"], ev("A.bpr_ayarli.recall@10.ort")["std"]
    rec("H.H11.beklenti_sd", "on_kayitli_yon_seed_sd_ease_le_bpr", "H11", bool(sd_e <= sd_b), "", rel(H11MD) + ";evidence.json",
        f"satir {satir_bul(h11, '**Seed sd') + 1} ('ease-ayarli sd <= bpr-ayarli sd') vs A.ease_ayarli/A.bpr_ayarli.recall@10.ort std", ease_sd=sd_e, bpr_sd=sd_b,
        kaynak_idler=["A.ease_ayarli.recall@10.ort", "A.bpr_ayarli.recall@10.ort"], turetilmis="karsilastirma", eksen="hipotez kartlari (Tur 5)",
        uyari=(None if sd_e <= sd_b else "on-kayitli ikincil yon beklentisi tutmadi: EASE tohum sd'si BPR'dan buyuk. Mekanizma notu: EASE'te tohum etkisi yalniz bolmeden gelir; "
               "bolme kaynakli varyans iki modelde ortaktir ve eslestirilmis farkin sd'si (A5.esl.ease_ayarli_eksi_bpr_ayarli.recall@10.fark std) kucuktur. Karar kuralina girmez."))

    # ------------------------------------------------------------ (7) TEST İKİNCİ AÇILIŞ (k5b-test) — TE2.*
    KQ = DWS / "preregistration" / "queues" / "k5b-test.jsonl"
    sat = [json.loads(l) for l in KQ.read_text(encoding="utf-8").splitlines() if l.strip()]
    ebeveyn = {(d["varyant"], int(d["seed"])): d["ebeveyn"] for d in sat}
    assert set(ebeveyn) == {("ease-ayarli-test", s) for s in SEEDS}, "k5b-test kuyrugu beklenen yapida degil (yalniz ease-ayarli x 5 tohum)"
    te_runs = []
    for i, s in enumerate(SEEDS):
        gec = []
        for a in sorted(glob.glob(str(DWS / "runs" / f"*_ease-ayarli-test_s{s}"))):
            d = Path(a)
            if d.name.split("_", 1)[1] != f"ease-ayarli-test_s{s}" or not (d / ".done").exists() or not (d / "metrics.json").exists():
                continue
            dn = json.loads((d / ".done").read_text(encoding="utf-8"))
            if int(dn.get("rc", 1)) == 0 and dn["metrics"].get("test_kilidi") == "ACIK":
                gec.append(d.name)
        assert gec, f"k5b-test eksik: s{s}"
        run = gec[-1]; mt = done(run)["metrics"]
        for eski in gec[:-1]:
            assert all(done(eski)["metrics"][a] == mt[a] for a in VALID_ALAN + TEST_METR), (eski, run)
        assert cfg(run)["kuyruk"] == "k5b-test" and int(mt["seed"]) == s
        par = ebeveyn[("ease-ayarli-test", s)]; pm = done(par)["metrics"]; dm = done(T5["ease-ayarli"][i])["metrics"]
        assert par == T5["ease-ayarli"][i], (par, T5["ease-ayarli"][i])
        for a in VALID_ALAN:
            assert mt[a] == pm[a] == dm[a], f"{run}: {a} ebeveynle bit-bit ayni degil"
        for a in ["model", "konfig", "override", "split_parmak_izi"]:
            assert mt[a] == pm[a], (run, a)
        te_runs.append(run)
    # ilk açılışın BPR / LightGCN ayarlı test kayıtları (TE.*): koşumları defterdeki doğrulama koşumlarının yeniden eğitimi
    for mod in ["bpr", "itemknn", "neumf", "lightgcn"]:
        for i, s in enumerate(SEEDS):
            k_ = ev(f"TE.{mod}_ayarli.recall@10.s{s}")
            tr_ = k_["run_ids"][0]
            assert done(tr_)["metrics"]["valid_recall@10"] == done(T3[f"{mod}-ayarli"][1][i])["metrics"]["valid_recall@10"], (mod, s)
    TEST_IZIN = g["TEST_IZIN"]
    TEST_IZIN[0] = True
    try:
        kw_t = dict(bolum="test", eksen="ayarli (K5b test, ikinci acilis)")
        TV = {}
        for m in TEST_METR:
            km = m.replace("test_", "")
            vals = []
            for s, run in zip(SEEDS, te_runs):
                v = done(run)["metrics"][m]; vals.append(float(v))
                rec(f"TE2.ease_ayarli.{km}.s{s}", m, "EASE (ayarli)", v, "", rel(DWS / "runs" / run / ".done"), f"metrics.{m}", run_ids=[run], seed=s,
                    ebeveyn=ebeveyn[("ease-ayarli-test", s)], **kw_t)
            a = np.array(vals)
            rec(f"TE2.ease_ayarli.{km}.ort", m, "EASE (ayarli)", r6(a.mean()), "", srcs(te_runs), f"metrics.{m}, n=5 seed ortalamasi", std=r6(a.std(ddof=1)), n=5,
                run_ids=te_runs, hesap="ort, std(ddof=1)", **kw_t)
            TV[km] = a
        rec("TE2.ease_ayarli.valid_eslesme_maxfark", "test_kosumu_valid_metrikleri_ebeveynle_max_fark", "EASE (ayarli)", 0.0, "", srcs(te_runs),
            f"metrics.{{{','.join(VALID_ALAN)}}} vs k5b-test ebeveyni ve defter kosumu A.ease_ayarli (assert ==); model/konfig/override/split ayni", n=5, run_ids=te_runs,
            ebeveynler=[ebeveyn[("ease-ayarli-test", s)] for s in SEEDS], defter_kosumlari=list(T5["ease-ayarli"]), **kw_t)
        bitis = sorted(done(r)["bitis"] for r in te_runs)
        ilk = sorted(done(ev(f"TE.{m_}.recall@10.s{s}")["run_ids"][0])["bitis"] for m_ in ["bpr", "bpr_ayarli", "itemknn", "itemknn_ayarli", "neumf", "neumf_ayarli",
                                                                                            "lightgcn", "lightgcn_ayarli"] for s in SEEDS)
        rec("TE2.acilis_beyani", "test_acilis_sayisi", "-", 2, "acilis", srcs(te_runs) + ";DWS/kuyruk/k5-test.jsonl;" + rel(KQ),
            ".done bitis zamanlari: 1. acilis k5-test (8 kol x 5 tohum), 2. acilis k5b-test (yalniz ease-ayarli x 5 tohum)",
            acilis1={"kuyruk": "k5-test", "kosum": len(ilk), "ilk_bitis": ilk[0], "son_bitis": ilk[-1]},
            acilis2={"kuyruk": "k5b-test", "kosum": len(te_runs), "ilk_bitis": bitis[0], "son_bitis": bitis[-1]},
            aciklama="ZORUNLU BEYAN: aday modeller (EASE^R, MultiVAE) 1. acilistan SONRA eklendi; kazanan yalniz dogrulamada on-kayitli kuralla secildi (H11.md test kilidi kurali)",
            **kw_t)

        def te_esl(base, ad, c, e_, src, run_ids, km, eksen, ek_ids):
            d = np.round(np.asarray(c) - np.asarray(e_), 6)
            npoz, nsif, nneg = int((d > 0).sum()), int((d == 0).sum()), int((d < 0).sum())
            p = pt(d); lo, hi, se = ga(d)
            rec(f"{base}.{km}.fark", f"test_esl_fark_{km}", ad, r6(d.mean()), "", src, f"metrics.test_{km}: cocuk - referans, ayni seed", std=r6(d.std(ddof=1)), n=5,
                std_anlami="sd_fark", pozitif_seed=npoz, sifir_seed=nsif, negatif_seed=nneg, seed_degerleri=[float(x) for x in d], run_ids=run_ids,
                kaynak_idler=ek_ids, bolum="test", eksen=eksen)
            rec(f"{base}.{km}.p_t", f"test_esl_t_p_{km}", ad, None if p is None else sig(p), "", src, f"metrics.test_{km}", n=5,
                hesap="eslestirilmis t (ttest_1samp(d) = ttest_rel), iki yonlu, tohum duzeyi", bolum="test", eksen=eksen)
            rec(f"{base}.{km}.pozitif_seed_sayisi", "test_fark_pozitif_seed_sayisi", ad, npoz, "seed", src, f"metrics.test_{km}; d>0 (d=0: {nsif}, d<0: {nneg})", n=5,
                bolum="test", eksen=eksen)
            if (d != 0).any():
                rec(f"{base}.{km}.p_wilcoxon", f"test_wilcoxon_p_{km}", ad, sig(stats.wilcoxon(c, e_).pvalue), "", src, f"metrics.test_{km}", n=5,
                    hesap="scipy.stats.wilcoxon (iki yonlu)", not_="n=5'te ulasilabilecek en kucuk p 0.0625", bolum="test", eksen=eksen)
            rec(f"{base}.{km}.ga95", f"test_esl_fark_ga95_{km}", ad, [r6(lo), r6(hi)], "", src, f"metrics.test_{km}, ayni tohum, n=5", ort=r6(d.mean()), se=r6(se), df=4,
                hesap="ort +- t(0.975, df=4) * sd/sqrt(5)", kaynak_idler=[f"{base}.{km}.fark"], bolum="test", eksen=eksen)
            return d, p

        TE2D = {}
        for refm in ["bpr", "lightgcn"]:
            for m in TEST_METR:
                km = m.replace("test_", "")
                ids = [f"TE.{refm}_ayarli.{km}.s{s}" for s in SEEDS]
                rv = np.array([ev(i)["deger"] for i in ids], float)
                rruns = [ev(i)["run_ids"][0] for i in ids]
                base = f"TE2.esl.ease_ayarli_eksi_{refm}_ayarli"
                TE2D[(refm, km)] = te_esl(base, f"EASE (ayarli) - {MODEL_AD[refm + '-ayarli']}", TV[km], rv, srcs(te_runs + rruns), te_runs + rruns, km,
                                          f"ayarli, test (2. acilis EASE vs 1. acilis {MODEL_AD[refm + '-ayarli']})",
                                          [f"TE2.ease_ayarli.{km}.s{s}" for s in SEEDS] + ids)
        # test ailesi (H11.md test kuralı 3: NDCG@10 ikincil; 2 testlik ailede Holm)
        ps = [TE2D[("bpr", "recall@10")][1], TE2D[("bpr", "ndcg@10")][1]]
        adj = holm(ps)
        rec("TE2.ST.aile.test", "holm_ailesi", "-", 2, "test", "evidence.json (turetilmis);" + rel(H11MD),
            f"H11.md satir {satir_bul(h11, 'Test NDCG@10 ikincil ölçüttür') + 1}: test ailesi = EASE (ayarli) - BPR (ayarli) test R@10 ve NDCG@10",
            uyeler=["TE2.esl.ease_ayarli_eksi_bpr_ayarli.recall@10", "TE2.esl.ease_ayarli_eksi_bpr_ayarli.ndcg@10"], alfa=0.05, ret_sayisi=int(sum(a < 0.05 for a in adj)),
            hesap="Holm (1979)", **kw_t)
        for km, a, p in zip(["recall@10", "ndcg@10"], adj, ps):
            rec(f"TE2.ST.ease_ayarli_eksi_bpr_ayarli.{km}.p_holm_test", f"test_holm_duzeltilmis_p_{km}", "EASE (ayarli) - BPR (ayarli)", sig(a), "", "evidence.json (turetilmis)",
                f"TE2.ST.aile.test uzerinde Holm; ham p = TE2.esl.ease_ayarli_eksi_bpr_ayarli.{km}.p_t", ham_p=sig(p), anlamli_005=bool(a < 0.05),
                kaynak_idler=[f"TE2.esl.ease_ayarli_eksi_bpr_ayarli.{km}.p_t", "TE2.ST.aile.test"], **kw_t)
        dT, pT = TE2D[("bpr", "recall@10")]
        cikis = "A" if (dT.mean() >= ESIK and pT < 0.05) else ("B (yon teyidi, marj yok)" if (0 < dT.mean() < ESIK and pT < 0.05) else "B")
        rec("TE2.karar", "test_karari_cikis", "EASE (ayarli) - BPR (ayarli)", cikis, "", rel(H11MD) + ";evidence.json",
            f"H11.md satir {satir_bul(h11, '**Test kararı (ön-kayıtlı):**') + 1}: Cikis A <=> Delta_test >= +0.008 VE p < 0.05 (test R@10, eslestirilmis t, n=5)",
            delta_test=r6(dT.mean()), p_t=sig(pT), kaynak_idler=["TE2.esl.ease_ayarli_eksi_bpr_ayarli.recall@10.fark", "TE2.esl.ease_ayarli_eksi_bpr_ayarli.recall@10.p_t"],
            turetilmis="on-kayitli kural", **kw_t)
        # ilk açılış koşumlarından ayarlı-BPR referanslı test farkları (ana tablo test sütunları; yeni hesap, aynı koşumlar)
        for mod in ["itemknn", "neumf", "lightgcn"]:
            for km in ["recall@10", "ndcg@10"]:
                ic = [f"TE.{mod}_ayarli.{km}.s{s}" for s in SEEDS]; ir = [f"TE.bpr_ayarli.{km}.s{s}" for s in SEEDS]
                cv = np.array([ev(i)["deger"] for i in ic], float); rv = np.array([ev(i)["deger"] for i in ir], float)
                rr = [ev(i)["run_ids"][0] for i in ic + ir]
                te_esl(f"TE.bprref.ayarli.{mod}_ayarli_eksi_bpr_ayarli", f"{MODEL_AD[mod + '-ayarli']} - BPR (ayarli)", cv, rv, srcs(rr), rr, km,
                       "ayarli, test (1. acilis; referans ayarli BPR, ana tablo)", ic + ir)
            if mod == "lightgcn":  # mevcut ters yönlü kayıtla çapraz denetim
                assert abs(ev("TE.bprref.ayarli.lightgcn_ayarli_eksi_bpr_ayarli.recall@10.fark")["deger"] + ev("TE.esl.ayarli.bpr_ayarli_eksi_lightgcn_ayarli.recall@10.fark")["deger"]) < 2e-6
        # ayarlı eksen test sıralaması (5 model; EASE 2. açılış) — betimsel
        for km in ["recall@10", "ndcg@10"]:
            mods = ["bpr", "itemknn", "neumf", "lightgcn", "ease"]
            ort_t = {m_: (ev(f"TE.{m_}_ayarli.{km}.ort")["deger"] if m_ != "ease" else ev(f"TE2.ease_ayarli.{km}.ort")["deger"]) for m_ in mods}
            ort_v = {m_: ev(f"A.{m_}_ayarli.{km}.ort")["deger"] for m_ in mods}
            st_ = sorted(mods, key=lambda x: -ort_t[x]); sv_ = sorted(mods, key=lambda x: -ort_v[x])
            tau = stats.kendalltau([ort_v[m_] for m_ in mods], [ort_t[m_] for m_ in mods])
            rec(f"TE2.ayarli.{km}.siralama", f"test_siralamasi_{km}", "ayarli eksen (5 model)", [MODEL_AD[m_ + "-ayarli"] for m_ in st_], "", "evidence.json (turetilmis)",
                f"TE.*_ayarli.{km}.ort ve TE2.ease_ayarli.{km}.ort buyukten kucuge", dogrulama_siralamasi=[MODEL_AD[m_ + "-ayarli"] for m_ in sv_],
                test_degerleri={MODEL_AD[m_ + "-ayarli"]: ort_t[m_] for m_ in mods}, kendall_tau=r6(tau.statistic), n_model=5,
                kaynak_idler=[f"TE.{m_}_ayarli.{km}.ort" for m_ in mods if m_ != "ease"] + [f"TE2.ease_ayarli.{km}.ort"],
                aciklama="iki acilisin birlesimi (EASE 2. acilis); MultiVAE test acilmadi; tau betimsel (n=5)", **kw_t)
    finally:
        TEST_IZIN[0] = False

    # ------------------------------------------------------------ (8) popülerlik / aktivite kırılımı (KR5.*) — hata_analizi.py tanımları birebir
    KR_MOD = ["bpr-ayarli", "lightgcn-ayarli", "ease-ayarli", "multivae-ayarli"]
    KR_MET = [("genel", "tum", "recall@10"), ("genel", "tum", "ndcg@10"), ("populerlik", "oneri", "head20_payi"), ("populerlik", "oneri", "coverage@10"),
              ("populerlik", "oneri", "maruziyet_gini"), ("populerlik", "oneri", "ort_train_pop"), ("populerlik", "oneri/valid", "pop_yanlilik_orani"),
              ("isabet_oge", "kuyruk80", "valid_isabet_orani"), ("isabet_oge", "head20", "valid_isabet_orani"), ("isabet_oge", "kuyruk80", "kacirilanlarin_kuyruk_payi"),
              ("isabet_oge_bant", "P2", "valid_isabet_orani"), ("isabet_oge_bant", "P2", "oneri_pay"),
              ("aktivite_ceyrek", "Q1_seyrek", "hit@10"), ("aktivite_ceyrek", "Q1_seyrek", "recall@10"), ("aktivite_ceyrek", "Q4_yogun", "recall@10")]
    KRV = {}
    for s in SEEDS:
        sp = json.loads((DWS / "data" / "splits" / f"ml-100k_RS811_RO_user_seed{s}.json").read_text(encoding="utf-8"))
        sp.pop("test", None)  # TEST KİLİTLİ: etiketlere bakılmaz
        tr = pd.DataFrame(sp["train"], columns=["user_id", "item_id"]).astype(int)
        va = pd.DataFrame(sp["valid"], columns=["user_id", "item_id"]).astype(int)
        del sp
        pop = tr.groupby("item_id").size()
        pop_full = pd.Series(0, index=range(1, N_ITEM + 1)).add(pop, fill_value=0).astype(int)
        sirali = pd.DataFrame({"item_id": pop_full.index, "pop": pop_full.values}).sort_values(["pop", "item_id"], ascending=[False, True]).reset_index(drop=True)
        head_set = set(sirali["item_id"].iloc[:int(round(0.2 * N_ITEM))])
        sirali["pop_bant"] = pd.qcut(np.arange(N_ITEM), 5, labels=["P1_en_populer", "P2", "P3", "P4", "P5_kuyruk"])
        bant = dict(zip(sirali["item_id"], sirali["pop_bant"]))
        va_set = va.groupby("user_id")["item_id"].apply(set).to_dict()
        n_train_u = tr.groupby("user_id").size()
        va["head"] = va["item_id"].isin(head_set); va["pop"] = va["item_id"].map(pop_full).fillna(0); va["bant"] = va["item_id"].map(bant)
        for var in KR_MOD:
            run = R[var][SEEDS.index(s)]
            pu = pd.read_csv(DWS / "runs" / run / "per_user_valid.csv"); pr = pd.read_csv(DWS / "runs" / run / "preds_valid_top10.csv")
            hc = pr.groupby("user_id")["hit"].sum()
            assert np.allclose((hc / pu.set_index("user_id")["n_valid"]).reindex(pu["user_id"]).values, pu["recall@10"].values, atol=1e-5), run
            assert (pr["item_id"].map(pop_full).values == pr["item_train_pop"].values).all(), run
            assert (pu.set_index("user_id")["n_valid"] == pd.Series({u: len(v) for u, v in va_set.items()}).reindex(pu["user_id"]).values).all(), run
            assert (pu.set_index("user_id")["n_train"] == n_train_u.reindex(pu["user_id"]).values).all(), run
            d = pu.copy(); d["n_train"] = d["user_id"].map(n_train_u)
            d["akt"] = pd.qcut(d["n_train"], 4, labels=["Q1_seyrek", "Q2", "Q3", "Q4_yogun"])
            pr = pr.copy(); pr["pop"] = pr["item_id"].map(pop_full); pr["head"] = pr["item_id"].isin(head_set); pr["bant"] = pr["item_id"].map(bant)
            maruz = pr["item_id"].value_counts().reindex(range(1, N_ITEM + 1), fill_value=0).sort_values().values
            n = len(maruz)
            hitset = set(zip(pr.loc[pr["hit"] == 1, "user_id"], pr.loc[pr["hit"] == 1, "item_id"]))
            vv = va.copy(); vv["isabet"] = [(u, i_) in hitset for u, i_ in zip(vv["user_id"], vv["item_id"])]
            miss = vv.loc[~vv["isabet"]]
            q = {gq: sq for gq, sq in d.groupby("akt", observed=True)}
            val = {("genel", "tum", "recall@10"): d["recall@10"].mean(), ("genel", "tum", "ndcg@10"): d["ndcg@10"].mean(),
                   ("populerlik", "oneri", "head20_payi"): pr["head"].mean(), ("populerlik", "oneri", "coverage@10"): pr["item_id"].nunique() / N_ITEM,
                   ("populerlik", "oneri", "maruziyet_gini"): float((2 * np.arange(1, n + 1) - n - 1).dot(maruz) / (n * maruz.sum())),
                   ("populerlik", "oneri", "ort_train_pop"): pr["pop"].mean(), ("populerlik", "oneri/valid", "pop_yanlilik_orani"): pr["pop"].mean() / va["pop"].mean(),
                   ("isabet_oge", "kuyruk80", "valid_isabet_orani"): vv.loc[~vv["head"], "isabet"].mean(), ("isabet_oge", "head20", "valid_isabet_orani"): vv.loc[vv["head"], "isabet"].mean(),
                   ("isabet_oge", "kuyruk80", "kacirilanlarin_kuyruk_payi"): (~miss["head"]).mean(),
                   ("isabet_oge_bant", "P2", "valid_isabet_orani"): vv.loc[vv["bant"] == "P2", "isabet"].mean(), ("isabet_oge_bant", "P2", "oneri_pay"): (pr["bant"] == "P2").mean(),
                   ("aktivite_ceyrek", "Q1_seyrek", "hit@10"): q["Q1_seyrek"]["hit@10"].mean(), ("aktivite_ceyrek", "Q1_seyrek", "recall@10"): q["Q1_seyrek"]["recall@10"].mean(),
                   ("aktivite_ceyrek", "Q4_yogun", "recall@10"): q["Q4_yogun"]["recall@10"].mean()}
            assert abs(val[("genel", "tum", "recall@10")] - mget(run, "valid_recall@10")) < 1e-3
            for k_, v_ in val.items():
                KRV.setdefault((var, k_), []).append(float(v_))
    # doğrulama: bpr-ayarli için DWS tur3-kirilim-seed.csv (hata_analizi.py çıktısı) ile birebir
    TS3 = DWS / "results" / "tur3-kirilim-seed.csv"
    rows3 = list(csv.DictReader(open(TS3, encoding="utf-8")))
    mx, nchk = 0.0, 0
    for (bol, grp, met) in KR_MET:
        for i, s in enumerate(SEEDS):
            hit = [r for r in rows3 if r["bolum"] == bol and r["grup"] == grp and r["model"] == "bpr-ayarli" and r["seed"] == str(s) and r["metrik"] == met]
            assert len(hit) == 1, (bol, grp, met, s)
            mx = max(mx, abs(float(hit[0]["deger"]) - KRV[("bpr-ayarli", (bol, grp, met))][i])); nchk += 1
    assert mx < 1e-6, f"KR5 yeniden hesap tur3-kirilim-seed.csv ile uyusmuyor: {mx}"
    kw_k = dict(eksen="populerlik/aktivite kirilimi (ayarli eksen, Tur 5)",
                tanim="DWS/scripts/hata_analizi.py tanimlari birebir: head = train populerligine gore ust %20 oge (336; esitlikte item_id artan), kuyruk = kalan %80; "
                      "P2 = populerlik sirasinin 2. beste biri; Q1..Q4 = kullanici n_train ceyrekleri (pd.qcut); coverage = onerilen benzersiz oge / 1682")
    kr_src = lambda var: ";".join(rel(DWS / "runs" / r / "preds_valid_top10.csv") for r in R[var]) + ";DWS/data/splits/ml-100k_RS811_RO_user_seed{2020..2024}.json (yalniz train/valid)"
    rec("KR5.dogrulama.bpr_ayarli_tur3_eslesme", "max_mutlak_fark_yeniden_hesap_vs_hata_analizi", "BPR (ayarli)", sig(mx, 3) if mx else 0.0, "",
        rel(TS3) + ";" + kr_src("bpr-ayarli"), f"{len(KR_MET)} metrik x 5 tohum = {nchk} hucre (CSV 6 hane)", n_hucre=nchk, run_ids=list(R["bpr-ayarli"]), **kw_k,
        aciklama="yeniden hesap yolu (tur5_ekler.py §8) DWS hata analizi ciktisini birebir uretir; EASE/LightGCN/MultiVAE ayarli icin DWS'te hazir kirilim yok, ayni yolla hesaplandi (yeni kosum yok)")
    for var in KR_MOD:
        for (bol, grp, met) in KR_MET:
            v = KRV[(var, (bol, grp, met))]
            idb = f"KR5.{KISA[var]}.{bol}.{grp}.{met}".replace("/", "_per_")
            for s, x in zip(SEEDS, v):
                rec(f"{idb}.s{s}", f"{bol}:{grp}:{met}", MODEL_AD[var], r6(x), "", rel(DWS / "runs" / R[var][SEEDS.index(s)] / "preds_valid_top10.csv"), "yeniden hesap (hata_analizi.py tanimi)",
                    seed=s, run_ids=[R[var][SEEDS.index(s)]], **kw_k)
            a = np.array(v)
            rec(f"{idb}.ort", f"{bol}:{grp}:{met}", MODEL_AD[var], r6(a.mean()), "", kr_src(var), "5 tohum ortalamasi", std=r6(a.std(ddof=1)), n=5, run_ids=list(R[var]), **kw_k)
    for c, r_ in [("ease-ayarli", "bpr-ayarli"), ("ease-ayarli", "lightgcn-ayarli"), ("multivae-ayarli", "bpr-ayarli")]:
        for (bol, grp, met) in KR_MET:
            if (bol, grp) == ("genel", "tum"):
                continue
            d = np.round(np.array(KRV[(c, (bol, grp, met))]) - np.array(KRV[(r_, (bol, grp, met))]), 9)
            p = pt(d); lo, hi, se = ga(d)
            idb = f"KR5.esl.{KISA[c]}_eksi_{KISA[r_]}.{bol}.{grp}.{met}".replace("/", "_per_")
            rec(idb, f"esl_fark_{bol}:{grp}:{met}", f"{MODEL_AD[c]} - {MODEL_AD[r_]}", r6(d.mean()), "", kr_src(c) + ";" + kr_src(r_), "KR5.*.s* farki, ayni tohum",
                std=r6(d.std(ddof=1)), n=5, p_t=None if p is None else sig(p), ga95=[r6(lo), r6(hi)], pozitif_seed=int((d > 0).sum()),
                seed_degerleri=[r6(x) for x in d], hesap="eslestirilmis t (ttest_1samp(d)), n=5; GA ort +- t(0.975,4) sd/sqrt(5)", aile="kesifsel (Holm ailesi disi)",
                run_ids=list(R[c]) + list(R[r_]), **kw_k)
    # ön-kayıtlı ikincil yön beklentileri (H11: P2 isabeti ease > bpr; H12: Q1 Hit@10 multivae >= bpr)
    for kart, idb, metin in [("H11", "KR5.esl.ease_ayarli_eksi_bpr_ayarli.isabet_oge_bant.P2.valid_isabet_orani", "P2 bandi isabeti: ease > bpr (yon hipotezi, sayisal kaynak yok)"),
                             ("H12", "KR5.esl.multivae_ayarli_eksi_bpr_ayarli.aktivite_ceyrek.Q1_seyrek.hit@10", "Q1 Hit@10: multivae >= bpr-ayarli (yon, Liang Sekil 3, nitel)")]:
        k_ = ev(idb)
        ok = (k_["deger"] > 0) if kart == "H11" else (k_["deger"] >= 0)
        rec(f"H.{kart}.ikincil_yon", "on_kayitli_ikincil_yon_beklentisi_tuttu_mu", kart, bool(ok), "", rel(DWS / "preregistration" / "hypotheses" / f"{kart}.md") + ";evidence.json",
            f"'Yan etkiler' / 'Beklenen etki' satiri: {metin} vs {idb}", olculen=k_["deger"], p_t=k_["p_t"], pozitif_seed=k_["pozitif_seed"], kaynak_idler=[idb],
            turetilmis="karsilastirma", eksen="hipotez kartlari (Tur 5)",
            uyari=(None if ok else "on-kayitli ikincil yon beklentisi tutmadi (karar kuralina girmez; raporlanir)"))

    # ------------------------------------------------------------ (9) maliyet, elenen / duman koşumlar
    for var, runs in T5.items():
        ms = [done(r)["metrics"] for r in runs]
        rec(f"C.{KISA[var]}.sure_ort", "kosum_suresi_ort", MODEL_AD[var], r6(np.mean([done(r)["sure_sn"] for r in runs])), "s", srcs(runs), "sure_sn, 5 seed ort", n=5, run_ids=list(runs))
        rec(f"C.{KISA[var]}.epoch_sayisi_ort", "epoch_sayisi_ort", MODEL_AD[var], r6(np.mean([m["epoch_sayisi"] for m in ms])), "epoch", srcs(runs), "metrics.epoch_sayisi, 5 seed ort",
            n=5, run_ids=list(runs))
        rec(f"C.{KISA[var]}.n_param", "parametre_sayisi", MODEL_AD[var], ms[0]["n_param"], "", rel(DWS / "runs" / runs[0] / ".done"), "metrics.n_param", run_ids=[runs[0]],
            aciklama=("RecBole EASE dummy_param=1; ogrenilen agirlik B matrisi 1683x1683 (H11 karti)" if var.startswith("ease") else None))
        nb = sorted({int(m["n_train_batch"]) for m in ms})
        assert len(nb) == 1, (var, nb)
        rec(f"C.{KISA[var]}.n_train_batch", "egitim_yigini_sayisi_epoch_basina", MODEL_AD[var], nb[0], "adim/epoch", srcs(runs), "metrics.n_train_batch (5 kosum, hepsi esit)",
            run_ids=list(runs), aciklama=("RecBole 1.2.1 MultiVAE -> UserDataLoader: yigin basina 2048 kullanici, 943 kullanici -> epoch basina 1 guncelleme (H12.md Sonuc)"
                                          if var.startswith("multivae") else "EASE kapali form; n_train_batch yalniz veri yukleyici gecisi"))
    for mod in ["ease", "multivae"]:
        run, ej, _ = ARAMA[mod]
        rec(f"C.arama.{mod}.sure_sn", "arama_kosum_suresi", f"arama-{mod}", done(run)["sure_sn"], "s", rel(DWS / "runs" / run / ".done"), "sure_sn", run_ids=[run],
            n_deneme=ej["gerceklesen_deneme"], arama_sure_sn=ej["arama_sure_sn"])
    kq = {}
    for d in sorted((DWS / "runs").iterdir()):
        if not d.is_dir() or not (d / "config.json").exists() or not (d / ".done").exists():
            continue
        q = json.loads((d / "config.json").read_text(encoding="utf-8")).get("kuyruk")
        if q in ("tur5-varsayilan", "tur5-arama", "tur5", "tur5-mv-varsayilan", "tur5-mv-arama-devam", "tur5-mv", "k5b-test"):
            kq.setdefault(q, []).append((d.name, float(done(d.name)["sure_sn"])))
    for q, lst in sorted(kq.items()):
        rec(f"C.kuyruk.{q}.sure_toplam", "kuyruk_damgali_kosum_suresi_toplami", "-", round(sum(x for _, x in lst) / 3600, 4), "CPU-saat", "DWS/runs/*/.done",
            f"sure_sn toplami, config.json kuyruk={q}", n_kosum=len(lst), run_ids=[x for x, _ in lst],
            aciklama=("test ikinci acilisi (yalniz ease-ayarli)" if q == "k5b-test" else None))
    for run, neden in sorted(ELENEN.items()):
        if run in elenen_once or "duman" in neden:
            continue
        rec(f"X.elenen.{run}", "kosum_gecersiz", run.split("_", 1)[1], neden, "", rel(DWS / "runs" / run), ".done / rc", run_ids=[run], leaderboard=False,
            aciklama="secim kurali: rc=0 + metrics.json + duman degil; bu kosum kanit DEGIL" + ("; yetim arama (bellek baskisiyla olduruldu, ayni satir tur5-mv-arama-devam ile yeniden kosuldu)"
                                                                                                if "arama-multivae" in run else ""))
    rec("X5.duman.elenen", "duman_filtresiyle_elenen_kosumlar", "-", sorted(DUMAN), "", "DWS/runs/*/.done", 'metrics.override regex "epochs": 3[,}]',
        n_kosum=len(DUMAN), override={k: DUMAN[k] for k in sorted(DUMAN)}, leaderboard=False,
        aciklama="sef 2026-10-12 notu: alt-dize filtresi 'epochs': 300'u de eliyordu; regex [,}] ile duzeltildi. 'epochs': 300 iceren dogrulama kosumlari ELENMEDI (assert: 5/5 her kol)")

    # şef hesabı çapraz denetimi (sonuclar/karar.md; 4 hane yuvarlama)
    SEF = [("A.ease_ayarli.recall@10.ort", 0.2419, "deger"), ("A.ease_ayarli.recall@10.ort", 0.0073, "std"),
           ("A5.esl.ease_ayarli_eksi_bpr_ayarli.recall@10.fark", 0.0113, "deger"), ("A5.esl.ease_ayarli_eksi_bpr_ayarli.recall@10.p_t", 0.00084, "deger"),
           ("A5.esl.ease_ayarli_eksi_bpr_ayarli.ndcg@10.fark", 0.0193, "deger"), ("A5.esl.ease_ayarli_eksi_bpr_ayarli.ndcg@10.p_t", 0.00018, "deger"),
           ("A5.esl.ease_ayarli_eksi_lightgcn_ayarli.recall@10.fark", 0.0097, "deger"), ("A5.esl.ease_ayarli_eksi_lightgcn_ayarli.recall@10.p_t", 0.0027, "deger"),
           ("A.multivae_ayarli.recall@10.ort", 0.2366, "deger"), ("A.multivae_ayarli.recall@10.ort", 0.0097, "std"),
           ("A5.esl.multivae_ayarli_eksi_bpr_ayarli.recall@10.fark", 0.0060, "deger"), ("A5.esl.multivae_ayarli_eksi_bpr_ayarli.recall@10.p_t", 0.081, "deger"),
           ("V5.esl.ease_eksi_bpr.recall@10.fark", 0.0300, "deger"), ("A.ease_ayarli.recall@10.ort", 0.2419, "deger"), ("V.ease.recall@10.ort", 0.2419, "deger"),
           ("V.multivae.recall@10.ort", 0.1980, "deger"), ("V.multivae.recall@10.ort", 0.0450, "std"),
           ("TE2.ease_ayarli.recall@10.ort", 0.2785, "deger"), ("TE2.ease_ayarli.recall@10.ort", 0.0077, "std"), ("TE2.ease_ayarli.ndcg@10.ort", 0.3267, "deger"),
           ("TE2.ease_ayarli.ndcg@10.ort", 0.0054, "std"), ("TE2.esl.ease_ayarli_eksi_bpr_ayarli.recall@10.fark", 0.0204, "deger"),
           ("TE2.esl.ease_ayarli_eksi_bpr_ayarli.recall@10.p_t", 0.00013, "deger"), ("TE2.esl.ease_ayarli_eksi_bpr_ayarli.ndcg@10.fark", 0.0299, "deger"),
           ("TE2.esl.ease_ayarli_eksi_bpr_ayarli.ndcg@10.p_t", 8e-6, "deger"), ("TE2.esl.ease_ayarli_eksi_lightgcn_ayarli.recall@10.fark", 0.0210, "deger"),
           ("TE2.esl.ease_ayarli_eksi_lightgcn_ayarli.recall@10.p_t", 1.4e-5, "deger")]
    sef = []
    for i, beklenen, alan in SEF:
        v = ev(i)[alan]
        n_ = max(0, -int(math.floor(math.log10(abs(beklenen))))) + 1 if beklenen else 4
        ok = abs(round(v, n_ + 1) - beklenen) <= 0.5 * 10 ** (-(n_ + 1)) + 1e-12 or abs(float(f"{v:.2g}") - beklenen) < 1e-12 or abs(round(v, 4) - beklenen) < 1e-9
        sef.append((i, alan, beklenen, v, ok))
    for i, alan, b_, v, ok in sef:
        if not ok:
            print(f"SEF UYUSMAZLIK: {i}.{alan} sef={b_} defter={v}")
    print(f"Tur5: sef hesabi {sum(x[4] for x in sef)}/{len(sef)} eslesti; KR5 dogrulama maxfark {mx:.2e} ({nchk} hucre); duman elenen {len(DUMAN)}")
    for i in ["ST.aile.v2", "ST.aile.tur5"]:
        k_ = ev(i); print(i, k_["deger"], "ret", k_["ret_sayisi"], "ham ret", k_["ham_ret_sayisi"])
    for b, m in YENI:
        print(f"  {b}.{m}: d={ev(b + '.' + m + '.fark')['deger']:+.5f} p={ev(b + '.' + m + '.p_t')['deger']} p_holm_v2={ev('ST.' + b + '.' + m + '.p_holm_v2')['deger']}")
    return {"T5": T5, "R": R, "V2": V2, "TE2": te_runs}
