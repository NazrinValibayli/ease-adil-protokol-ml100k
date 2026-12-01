# -*- coding: utf-8 -*-
"""Faz 5 (yeni makale, hakem-yeni-tur1) kanıt ekleri — build_evidence.py §(l) tarafından `uret(globals(), HAKEM1, TUR5)` ile çağrılır.

Yeni koşum/eğitim YOK; test etiketine bakılmaz. Eski kayıtlar yalnız OKUNUR (değiştirilmez); her yeni tanım YENİ id ile.
Okunanlar: DWS runs/*/{.done, recbole_config.txt, stdout.log}, runs/20261012-150244_arama-multivae_s2019/denemeler.jsonl,
hipotezler/H11.md, RecBole 1.2.1 kaynağı (model/general_recommender/{ease,multivae}.py; yalnız satır numarası için).

Yeni kayıtlar:
  ST.aile.birincil                         tek ön-kayıtlı birincil Holm ailesi = ST.aile.v2 (30); ST.aile.ana (22) ikincil (ilk dört turun ailesi)
  ST.aile.v2_vs_ana.karar_degisimi         22 ortak üyede 0.05 kararının aileye göre değişimi (+ üye başına iki p_Holm)
  C.kapasite.*                             EASE^R serbest ağırlık (kapalı form, TÜRETİLMİŞ), BPR/LightGCN/MultiVAE n_param (+ formül denetimi),
                                           gömme boyutu, negatif örnek sayısı, oranlar
  C.multivae.latent_dimension, C.multivae.z_boyutu   recbole_config.txt (128) ve stdout.log model özeti (kod çözücü girişi 64)
  V5.multivae.s2024_plato                  varsayılan MultiVAE tohum 2024: 0.1189 (best epoch 12) ~ Pop; beklenti-ihlali uyarısı
  H.H11.ikincil_analiz, H.H11.z1_mekanizma ön-kayıtlı ikincil ölçütler (KR5.* yeniden hesap; hata_analizi.py tanımları) özeti
  H.H11.beklenti_sd_yanlislandi            Z2 öngörüsü (sd ease <= sd bpr) — sayısal özet
  C.kuyruk.tur5_toplam, C.kuyruk.tur5_ve_test2_toplam, C.yetim.arama_multivae   Tur 5 maliyet toplamları
"""
import json
import re
from pathlib import Path

ANSI = re.compile(r"\x1b\[[0-9;]*m")
SEEDS = [2020, 2021, 2022, 2023, 2024]


def uret(g, h1, t5):
    rec, rel, DWS, KAYIT, sig, r6 = g["rec"], g["rel"], g["DWS"], g["KAYIT"], g["sig"], g["r6"]
    done = g["done"]
    satir_bul = h1["satir_bul"]
    ev = lambda i: next(k for k in KAYIT if k["id"] == i)
    R = t5["R"]

    def cfg_satir(run, dosya, desen):
        """recbole_config.txt / stdout.log içinde (ANSI temizlenmiş) desene uyan TEK satır: (satir_no 1-tabanli, metin)."""
        p = DWS / "runs" / run / dosya
        L = [ANSI.sub("", x) for x in p.read_text(encoding="utf-8", errors="replace").splitlines()]
        hits = [(i + 1, x.strip()) for i, x in enumerate(L) if re.search(desen, x)]
        assert len(hits) == 1, (run, dosya, desen, hits[:3])
        return hits[0]

    # ------------------------------------------------------------ (1) Holm: tek birincil aile = v2 (H11.md ön-kaydı)
    H11MD = DWS / "preregistration" / "hypotheses" / "H11.md"; h11 = H11MD.read_text(encoding="utf-8").splitlines()
    i_v2, i_rap = satir_bul(h11, "**Ana aile v2 (Tur 5):**"), satir_bul(h11, "- Rapor: her test için ham p, p_Holm(ana v2)")
    ana, v2 = ev("ST.aile.ana"), ev("ST.aile.v2")
    assert set(ana["uyeler"]) <= set(v2["uyeler"]) and v2["deger"] == 30 and ana["deger"] == 22
    rec("ST.aile.birincil", "birincil_holm_ailesi", "-", "ST.aile.v2", "", rel(H11MD) + ";evidence.json",
        f"H11.md satir {i_v2 + 1}-{i_rap + 1} ('Ana aile v2' + 'Rapor: her test icin ham p, p_Holm(ana v2)')",
        aile_boyutu=v2["deger"], ret_sayisi=v2["ret_sayisi"], ham_ret_sayisi=v2["ham_ret_sayisi"],
        ikincil_aile="ST.aile.ana", ikincil_aile_boyutu=ana["deger"], ikincil_ret_sayisi=ana["ret_sayisi"], ikincil_ham_ret_sayisi=ana["ham_ret_sayisi"],
        alt_aile_bilgi="ST.aile.tur5", test_ailesi="TE2.ST.aile.test",
        kaynak_idler=["ST.aile.v2", "ST.aile.ana", "ST.aile.tur5", "TE2.ST.aile.test"], eksen="istatistik (Faz 5, Holm birincil aile)",
        aciklama="Tek on-kayitli birincil aile v2'dir (H11.md, Tur 5 kosumlarindan ONCE yazildi); 22'lik aile ilk dort turun dogrulama sonuclari "
                 "goruldukten sonra tanimlandi (sec:yontem-sapma madde 6) ve ikincil olarak defterde kalir. Aile kosulludur: H13 yalniz H11 ve H12 OLDUR "
                 "alirsa kosulacakti (H11.md satir " + str(satir_bul(h11, "H13'ün koşulması önceki sonuçlara bağlı") + 1) + "); H13 kosulmadi, testleri aileye girmez. "
                 "Tablolarin rengi ve p_Holm hucreleri bu kayittan (p_holm_v2) gelir (build_tables.py, tablo_ana.py).")
    uyeler, degisen, cift = ana["uyeler"], [], {}
    for u in uyeler:
        pa, pv = ev(f"ST.{u}.p_holm_ana"), ev(f"ST.{u}.p_holm_v2")
        assert abs(pa["ham_p"] - pv["ham_p"]) <= 2e-3 * max(pa["ham_p"], 1e-4) + 1e-12, u
        cift[u] = {"ham_p": pa["ham_p"], "p_holm_ana": pa["deger"], "p_holm_v2": pv["deger"], "anlamli_ana": pa["anlamli_005"], "anlamli_v2": pv["anlamli_005"],
                   "kart": pa.get("kart")}
        if pa["anlamli_005"] != pv["anlamli_005"]:
            degisen.append(u)
    yeni_ret = [u for u in v2["uyeler"] if u not in uyeler and ev(f"ST.{u}.p_holm_v2")["anlamli_005"]]
    rec("ST.aile.v2_vs_ana.karar_degisimi", "holm_005_karari_degisen_test_sayisi", "-", len(degisen), "test", "evidence.json (turetilmis)",
        "ST.<uye>.p_holm_ana vs ST.<uye>.p_holm_v2, 22 ortak uye; anlamli_005 alanlarinin karsilastirmasi",
        degisen=degisen, ana_ret=[u for u in uyeler if cift[u]["anlamli_ana"]], v2_ret_ortak=[u for u in uyeler if cift[u]["anlamli_v2"]],
        v2_ret_yeni=yeni_ret, uyeler=cift, kaynak_idler=["ST.aile.ana", "ST.aile.v2"], turetilmis="karsilastirma", eksen="istatistik (Faz 5, Holm birincil aile)",
        aciklama="Aile buyudugunde p_Holm buyur (ya da esit kalir); 0.05 esigini gecen/gecmeyen karar degisimi burada sayilir.")

    # ------------------------------------------------------------ (2) kapasite (B6): EASE^R serbest ağırlık (türetilmiş), n_param
    n_item, n_item_pad, n_user_pad = ev("D.oge_sayisi")["deger"], ev("D.recbole_item_num_pad")["deger"], ev("D.recbole_user_num_pad")["deger"]
    assert n_item_pad == n_item + 1
    ease_run = R["ease-ayarli"][0]
    ln_l, tx_l = cfg_satir(ease_run, "recbole_config.txt", r"^\s*reg_weight\s*=")
    assert ev("C.ease_ayarli.n_param")["deger"] == 1 == done(ease_run)["metrics"]["n_param"]
    serbest = n_item * n_item - n_item
    rec("C.kapasite.ease.serbest_agirlik", "serbest_agirlik_sayisi", "EASE (ayarli ve varsayilan)", serbest, "agirlik",
        "RecBole 1.2.1 recbole/model/general_recommender/ease.py satir 39-51 (G = X^T X + lambda I; B = P / -diag(P); diag(B) = 0);D.oge_sayisi",
        "kapali form: |I| x |I| yogun B, diyagonal sifir -> |I|^2 - |I| (|I| = D.oge_sayisi)", turetilmis="|I|^2 - |I|, |I| = 1682",
        formul="1682^2 - 1682", oge_sayisi=n_item, recbole_n_param=1, recbole_n_param_id="C.ease_ayarli.n_param",
        B_boyutu_pad_dahil=[n_item_pad, n_item_pad], B_hucre_pad_dahil=n_item_pad * n_item_pad,
        pad_notu=("RecBole dolgu ogesi (id 0) etkilesimsizdir: G'nin 0. satir/sutunu yalniz lambda'dir, P'nin 0. satir/sutunu kosegen disinda sifir -> B'nin dolgu "
                  "satir/sutunu sifir; serbest agirlik sayisina girmez"),
        reg_weight_satiri=f"recbole_config.txt satir {ln_l}: {tx_l}", run_ids=[ease_run], kaynak_idler=["D.oge_sayisi", "D.recbole_item_num_pad", "C.ease_ayarli.n_param"],
        eksen="kapasite (Faz 5, hakem B6)",
        aciklama="RecBole n_param=1 yaniltir (yalniz dummy_param; B 'other_parameter' olarak tutulur). Agirliklar gradyanla ogrenilmez: tek hiperparametre "
                 "(lambda) ile kapali formdan belirlenir; 'serbest agirlik' = sifira kisitlanmamis B girdisi sayisi (kapasite olcusu, ogrenilen parametre degil).")
    kap = {}
    for var, ad in [("bpr-ayarli", "BPR"), ("lightgcn-ayarli", "LightGCN"), ("bpr-varsayilan", "BPR"), ("lightgcn-varsayilan", "LightGCN")]:
        run = R[var][0]
        ln_e, tx_e = cfg_satir(run, "recbole_config.txt", r"^\s*embedding_size\s*=")
        ln_n, tx_n = cfg_satir(run, "recbole_config.txt", r"^\s*train_neg_sample_args\s*=")
        ln_t, tx_t = cfg_satir(run, "stdout.log", r"Trainable parameters:")
        d = int(tx_e.split("=")[1]); nneg = int(re.search(r"'sample_num': (\d+)", tx_n).group(1)); npar = int(tx_t.split(":")[-1])
        k_ = "bpr_ayarli" if var == "bpr-ayarli" else ("lightgcn_ayarli" if var == "lightgcn-ayarli" else var.split("-")[0])
        assert npar == done(run)["metrics"]["n_param"] == ev(f"C.{k_}.n_param")["deger"] == (n_user_pad + n_item_pad) * d, (var, npar)
        kap[var] = (npar, d, nneg)
        if var.endswith("ayarli"):
            m_ = var.split("-")[0]
            rec(f"C.kapasite.{m_}.n_param", "parametre_sayisi", f"{ad} (ayarli; varsayilanla ayni)", npar, "parametre",
                f"{rel(DWS / 'runs' / run / 'stdout.log')};{rel(DWS / 'runs' / run / '.done')}", f"stdout.log satir {ln_t} ('{tx_t}'); .done metrics.n_param",
                formul=f"(|U|+1 + |I|+1) x d = ({n_user_pad} + {n_item_pad}) x {d}", embedding_size=d, run_ids=[run],
                kaynak_idler=[f"C.{k_}.n_param", "D.recbole_user_num_pad", "D.recbole_item_num_pad"], eksen="kapasite (Faz 5, hakem B6)")
            rec(f"C.kapasite.{m_}.embedding_size", "gomme_boyutu", f"{ad} (ayarli; aranmadi)", d, "", rel(DWS / "runs" / run / "recbole_config.txt"),
                f"satir {ln_e}: {tx_e}", run_ids=[run], eksen="kapasite (Faz 5, hakem B6)",
                aciklama="iki eksende RecBole varsayilani (64); ayarli eksen arama uzayina girmez (yontem: aranan boyutlar eta, agirlik azaltimi / katman)")
            rec(f"C.kapasite.{m_}.negatif_ornek", "pozitif_basina_negatif_ornek", f"{ad} (ayarli; aranmadi)", nneg, "", rel(DWS / "runs" / run / "recbole_config.txt"),
                f"satir {ln_n}: {tx_n}", run_ids=[run], eksen="kapasite (Faz 5, hakem B6)")
    assert kap["bpr-ayarli"] == kap["bpr-varsayilan"] and kap["lightgcn-ayarli"] == kap["lightgcn-varsayilan"]
    mv = R["multivae-ayarli"][0]; mvv = R["multivae-varsayilan"][0]
    ln_t, tx_t = cfg_satir(mv, "stdout.log", r"Trainable parameters:")
    npar_mv = int(tx_t.split(":")[-1])
    assert npar_mv == ev("C.multivae_ayarli.n_param")["deger"] == ev("C.multivae.n_param")["deger"]
    rec("C.kapasite.multivae.n_param", "parametre_sayisi", "MultiVAE (ayarli; [600] gizli katman)", npar_mv, "parametre",
        f"{rel(DWS / 'runs' / mv / 'stdout.log')};{rel(DWS / 'runs' / mv / '.done')}", f"stdout.log satir {ln_t} ('{tx_t}')",
        formul=f"({n_item_pad}*600+600) + (600*128+128) + (64*600+600) + (600*{n_item_pad}+{n_item_pad})",
        formul_deger=(n_item_pad * 600 + 600) + (600 * 128 + 128) + (64 * 600 + 600) + (600 * n_item_pad + n_item_pad),
        run_ids=[mv], kaynak_idler=["C.multivae_ayarli.n_param", "C.multivae.n_param"], eksen="kapasite (Faz 5, hakem B6)")
    assert ev("C.kapasite.multivae.n_param")["formul_deger"] == npar_mv
    rb = kap["bpr-ayarli"][0]
    for ad_, pay, payda, idp in [("ease_bolu_bpr", serbest, rb, ["C.kapasite.ease.serbest_agirlik", "C.kapasite.bpr.n_param"]),
                                 ("ease_bolu_multivae", serbest, npar_mv, ["C.kapasite.ease.serbest_agirlik", "C.kapasite.multivae.n_param"]),
                                 ("multivae_bolu_bpr", npar_mv, rb, ["C.kapasite.multivae.n_param", "C.kapasite.bpr.n_param"])]:
        rec(f"C.kapasite.oran.{ad_}", "kapasite_orani", ad_.replace("_bolu_", " / "), r6(pay / payda), "kat", "evidence.json (turetilmis)", f"{idp[0]} / {idp[1]}",
            pay=pay, payda=payda, kaynak_idler=idp, turetilmis="oran", eksen="kapasite (Faz 5, hakem B6)")

    # ------------------------------------------------------------ (3) MultiVAE gizil boyut (Ö6c), etkin β (Ö6b), s2024 platosu (Ö6d)
    for run, eks in [(mv, "ayarli"), (mvv, "varsayilan")]:
        ln, tx = cfg_satir(run, "recbole_config.txt", r"^\s*latent_dimension\s*=")
        assert int(tx.split("=")[1]) == 128
        if eks == "ayarli":
            ld_ln, ld_tx = ln, tx
        else:
            ldv = (ln, tx)
    ln_dec, tx_dec = cfg_satir(mv, "stdout.log", r"Linear\(in_features=64, out_features=600")
    ln_mu, tx_mu = cfg_satir(mv, "stdout.log", r"Linear\(in_features=600, out_features=128")
    rec("C.multivae.latent_dimension", "recbole_latent_dimension", "MultiVAE (ayarli ve varsayilan)", 128, "", rel(DWS / "runs" / mv / "recbole_config.txt"),
        f"satir {ld_ln}: {ld_tx}", varsayilan_kosum=f"{rel(DWS / 'runs' / mvv / 'recbole_config.txt')} satir {ldv[0]}: {ldv[1]}", run_ids=[mv, mvv],
        eksen="MultiVAE yapilandirmasi (Faz 5, hakem O6c)",
        aciklama="RecBole parametresi kodlayici CIKIS boyutudur (mu ve log sigma^2 birlikte); orneklenen z bunun yarisidir (C.multivae.z_boyutu)")
    rec("C.multivae.z_boyutu", "gizil_z_boyutu", "MultiVAE (ayarli ve varsayilan)", 64, "", rel(DWS / "runs" / mv / "stdout.log"),
        f"model ozeti satir {ln_mu} ('{tx_mu}', kodlayici cikisi 128 = mu + log sigma^2) ve satir {ln_dec} ('{tx_dec}', kod cozucu girisi 64)",
        recbole_kod="recbole/model/general_recommender/multivae.py satir 45 (decode_layer_dims[0] = lat_dim/2) ve 78-79 (mu = h[:, :lat_dim/2])",
        run_ids=[mv], kaynak_idler=["C.multivae.latent_dimension", "C.kapasite.multivae.n_param"], eksen="MultiVAE yapilandirmasi (Faz 5, hakem O6c)",
        aciklama="z=64: oteki modellerin gomme boyutuyla (64; C.kapasite.bpr.embedding_size) esit (H12.md adalet beyani). '128 boyutlu gizil uzay' ifadesi yanlistir.")
    eb = ev("AR.multivae.etkin_beta")
    assert eb["deger"] == 0.0 and ev("AR.multivae.secilen.anneal_cap")["deger"] == 0.0
    s24, be24, pop = ev("V.multivae.recall@10.s2024"), ev("V.multivae.best_epoch.s2024"), ev("V.kir.pop.genel.tum.recall@10")
    digr = [ev(f"V.multivae.recall@10.s{s}")["deger"] for s in SEEDS if s != 2024]
    rec("V5.multivae.s2024_plato", "valid_recall@10_erken_plato_tohumu", "MultiVAE (varsayilan)", s24["deger"], "", s24["kaynak_dosya"], s24["kaynak_konum"],
        seed=2024, best_epoch=be24["deger"], pop_recall=pop["deger"], fark_pop=r6(s24["deger"] - pop["deger"]), oteki_tohumlar_min_max=[min(digr), max(digr)],
        run_ids=s24["run_ids"], kaynak_idler=["V.multivae.recall@10.s2024", "V.multivae.best_epoch.s2024", "V.kir.pop.genel.tum.recall@10", "V.multivae.recall@10.ort"],
        eksen="varsayilan (Tur 5, H12)", plato_kurali="best_epoch < 30 (tahlil-tur1 §4; Sekil 2 'plato' isareti)",
        uyari=(f"Beklenti ihlali (beklenti-ihlali.md: egitilmis model analitik Pop duzeyinde): tohum 2024 valid R@10 {s24['deger']:.4f}, Pop {pop['deger']:.4f}; "
               f"en iyi epoch {be24['deger']} (varsayilan sabir 10 ile erken plato; epoch basina 1 guncelleme, C.multivae.n_train_batch). "
               "V.multivae.recall@10.ort std'sinin (0.0450) kaynagi bu tohumdur; ortalama yerine tohum basina raporla. Mekanizma (eksik egitim) olculmedi: "
               "yigin boyutu/epoch ablasyonu yok."))

    # ------------------------------------------------------------ (4) H11 ön-kayıtlı ikincil analiz (Ö7) — KR5.* (tur5_ekler §8) özet
    i_yan = satir_bul(h11, "| Yan etkiler / izlenecek ikincil metrikler")
    KAL = [("coverage@10", "KR5.esl.ease_ayarli_eksi_bpr_ayarli.populerlik.oneri.coverage@10", None),
           ("head20_payi", "KR5.esl.ease_ayarli_eksi_bpr_ayarli.populerlik.oneri.head20_payi", None),
           ("kuyruk80_isabeti", "KR5.esl.ease_ayarli_eksi_bpr_ayarli.isabet_oge.kuyruk80.valid_isabet_orani", None),
           ("P2_isabeti", "KR5.esl.ease_ayarli_eksi_bpr_ayarli.isabet_oge_bant.P2.valid_isabet_orani", "ease > bpr (yon hipotezi; mekanizmanin dogrudan sinamasi)"),
           ("P2_oneri_payi", "KR5.esl.ease_ayarli_eksi_bpr_ayarli.isabet_oge_bant.P2.oneri_pay", None),
           ("pop_yanlilik_orani", "KR5.esl.ease_ayarli_eksi_bpr_ayarli.populerlik.oneri_per_valid.pop_yanlilik_orani", "yon beklentisi YOK"),
           ("ort_train_pop", "KR5.esl.ease_ayarli_eksi_bpr_ayarli.populerlik.oneri.ort_train_pop", "yon beklentisi YOK"),
           ("Q1_hit@10", "KR5.esl.ease_ayarli_eksi_bpr_ayarli.aktivite_ceyrek.Q1_seyrek.hit@10", "~ BPR"),
           ("Q4_recall@10", "KR5.esl.ease_ayarli_eksi_bpr_ayarli.aktivite_ceyrek.Q4_yogun.recall@10", None)]
    ozet = {}
    for ad_, i_, bek in KAL:
        k_ = ev(i_)
        ozet[ad_] = {"id": i_, "fark": k_["deger"], "ga95": k_["ga95"], "p_t": k_["p_t"], "pozitif_seed": k_["pozitif_seed"], "beklenti": bek,
                     "ease_ort": ev(i_.replace("KR5.esl.ease_ayarli_eksi_bpr_ayarli.", "KR5.ease_ayarli.") + ".ort")["deger"],
                     "bpr_ort": ev(i_.replace("KR5.esl.ease_ayarli_eksi_bpr_ayarli.", "KR5.bpr_ayarli.") + ".ort")["deger"]}
    q1 = ozet["Q1_hit@10"]
    rec("H.H11.ikincil_analiz", "on_kayitli_ikincil_olcutler_kosuldu_mu", "H11", True, "", rel(H11MD) + ";evidence.json",
        f"H11.md satir {i_yan + 1} ('Yan etkiler / izlenecek ikincil metrikler': hata_analizi.py --varyantlar bpr-ayarli,ease-ayarli) vs KR5.esl.ease_ayarli_eksi_bpr_ayarli.*",
        olcutler=ozet, yol="tur5_ekler.py §8: hata_analizi.py tanimlari birebir yeniden hesap; bpr-ayarli icin DWS tur3-kirilim-seed.csv ile esleme KR5.dogrulama.bpr_ayarli_tur3_eslesme",
        kaynak_idler=[x[1] for x in KAL] + ["KR5.dogrulama.bpr_ayarli_tur3_eslesme", "H.H11.ikincil_yon"], aile="kesifsel (Holm ailesi disi; ham p)",
        turetilmis="ozet", eksen="hipotez kartlari (Faz 5, hakem O7)",
        aciklama="Hakem O7 'kir.*ease* = 0' aramasi KR5.* onekini kapsamiyordu: ikincil analiz Faz 2 K6'da kosuldu (yeni kosum yok, egitim yok, test yok). "
                 "Q1 Hit@10 beklentisi (~BPR) GA sifiri kestigi icin tutarlidir (ayirt edilemedi).")
    p2, cov, hd, ky = ozet["P2_isabeti"], ozet["coverage@10"], ozet["head20_payi"], ozet["kuyruk80_isabeti"]
    rec("H.H11.z1_mekanizma", "on_kayitli_z1_mekanizmasi_destekleniyor_mu", "H11", False, "", rel(H11MD) + ";evidence.json",
        f"H11.md satir {satir_bul(h11, '| Mekanizma (neden işlesin?)') + 1} (Z1: kuyruk/P2 kutlesi) vs KR5 farklari",
        P2_isabet_farki=p2["fark"], kuyruk80_isabet_farki=ky["fark"], head20_payi_farki=hd["fark"], coverage_farki=cov["fark"],
        kaynak_idler=[p2["id"], ky["id"], hd["id"], cov["id"], "H.H11.ikincil_yon"], turetilmis="karsilastirma", eksen="hipotez kartlari (Faz 5, hakem O7)",
        uyari=("On-kayitli Z1 mekanizmasi (EASE^R tam rankli oldugu icin P2/kuyruga ulasir) OLCUMLE CELISIYOR: EASE^R'in P2 ve kuyruk-%80 isabeti BPR'dan dusuk, "
               "head-%20 payi yuksek, kapsama dusuk (5/5 tohum ayni yon). Kazanc populer ogelerde yogunlasiyor. Karar kuralina girmez; makalede ikincil "
               "on-kayitli ongorunun yanlislandigi olarak raporlanmali (secici raporlama yasagi)."))
    sd = ev("H.H11.beklenti_sd")
    rec("H.H11.beklenti_sd_yanlislandi", "on_kayitli_z2_sd_ongorusu_farki", "H11", r6(sd["ease_sd"] - sd["bpr_sd"]), "", sd["kaynak_dosya"], sd["kaynak_konum"],
        ease_sd=sd["ease_sd"], bpr_sd=sd["bpr_sd"], ongorulen="ease-ayarli sd <= bpr-ayarli sd (0.0059)", tuttu=bool(sd["deger"]),
        esl_fark_sd=ev("A5.esl.ease_ayarli_eksi_bpr_ayarli.recall@10.fark")["std"],
        kaynak_idler=["H.H11.beklenti_sd", "A.ease_ayarli.recall@10.ort", "A.bpr_ayarli.recall@10.ort", "A5.esl.ease_ayarli_eksi_bpr_ayarli.recall@10.fark"],
        turetilmis="ease_sd - bpr_sd", eksen="hipotez kartlari (Faz 5, hakem O7)",
        uyari=None if sd["deger"] else "Z2 ongorusu yanlislandi (0.0073 > 0.0059); karar kuralina girmez, raporlanir.")

    # ------------------------------------------------------------ (5) Tur 5 maliyet toplamları (B3)
    T5Q = ["tur5-varsayilan", "tur5-arama", "tur5", "tur5-mv-varsayilan", "tur5-mv-arama-devam", "tur5-mv"]
    ks = [ev(f"C.kuyruk.{q}.sure_toplam") for q in T5Q]
    top = round(sum(k["deger"] for k in ks), 4); nk = sum(k["n_kosum"] for k in ks)
    rec("C.kuyruk.tur5_toplam", "tur5_kuyruk_damgali_kosum_suresi_toplami", "-", top, "CPU-saat", "evidence.json (turetilmis)",
        " + ".join(f"C.kuyruk.{q}.sure_toplam" for q in T5Q), n_kosum=nk, bilesenler={q: k["deger"] for q, k in zip(T5Q, ks)},
        kaynak_idler=[f"C.kuyruk.{q}.sure_toplam" for q in T5Q], turetilmis="toplam (4 hane yuvarlanmis bilesenler)", eksen="maliyet (Faz 5, hakem B3)",
        aciklama="yalniz .done yazilmis kosumlar; oldurulen MultiVAE aramasi (C.yetim.arama_multivae) ve test ikinci acilisi (C.kuyruk.k5b-test) haric")
    k5b = ev("C.kuyruk.k5b-test.sure_toplam")
    rec("C.kuyruk.tur5_ve_test2_toplam", "tur5_ve_test_ikinci_acilis_suresi_toplami", "-", round(top + k5b["deger"], 4), "CPU-saat", "evidence.json (turetilmis)",
        "C.kuyruk.tur5_toplam + C.kuyruk.k5b-test.sure_toplam", n_kosum=nk + k5b["n_kosum"], kaynak_idler=["C.kuyruk.tur5_toplam", "C.kuyruk.k5b-test.sure_toplam"],
        turetilmis="toplam", eksen="maliyet (Faz 5, hakem B3)")
    yr = "20261012-150244_arama-multivae_s2019"
    dj = DWS / "runs" / yr / "denemeler.jsonl"
    D_ = [json.loads(x) for x in dj.read_text(encoding="utf-8").splitlines() if x.strip()]
    assert not (DWS / "runs" / yr / ".done").exists()
    rec("C.yetim.arama_multivae", "oldurulen_aramada_tamamlanan_deneme_sayisi", "arama-multivae (yetim)", len(D_), "deneme", rel(dj), "satir sayisi (her satir bir deneme)",
        egitim_sure_sn_toplam=r6(sum(float(x.get("egitim_sure_sn") or 0) for x in D_)), ilk_basla=D_[0].get("basla"), son_basla=D_[-1].get("basla"),
        run_ids=[yr], kaynak_idler=[f"X.elenen.{yr}"], eksen="maliyet (Faz 5, hakem B3)",
        aciklama=".done yok (bellek baskisiyla olduruldu); ayni komut tur5-mv-arama-devam kuyrugunda bastan kosuldu. Sure toplamlara GIRMEZ; "
                 "egitim_sure_sn_toplam yalniz tamamlanan denemelerin egitim suresidir (alt sinir).")
    print(f"Faz5: birincil aile v2 (ret {v2['ret_sayisi']}); ana->v2 karar degisen {len(degisen)} {degisen}; yeni ret {yeni_ret}; EASE serbest {serbest}; "
          f"BPR n_param {rb}; MultiVAE {npar_mv}; tur5 toplam {top} sa ({nk} kosum) + k5b {k5b['deger']}; yetim deneme {len(D_)}")
