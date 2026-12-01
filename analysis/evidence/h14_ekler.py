# -*- coding: utf-8 -*-
"""H14 kapasite kartı kanıt ekleri — build_evidence.py §(m) tarafından `uret(globals())` ile çağrılır.

Yalnız VALIDATION (test kilidi açılmadı). Girdi: DWS sonuclar/h14-kapasite.json (scripts/h14_analiz.py çıktısı);
her tohum değeri DWS runs/<run>/.done'dan yeniden okunup assert edilir. Eski kayıtlar değişmez; yeni id önekleri H14.* ve C.kapasite.<kol>.*.
"""
import json

KOLLAR = ["bpr-ayarli-d128", "bpr-ayarli-d256", "lightgcn-ayarli-d128", "lightgcn-ayarli-d256"]
MET = {"valid_recall@10": "recall@10", "valid_ndcg@10": "ndcg@10"}


def uret(g):
    rec, rel, DWS, done = g["rec"], g["rel"], g["DWS"], g["done"]
    P = DWS / "results" / "h14-kapasite.json"
    if not P.exists():
        print("h14_ekler: sonuclar/h14-kapasite.json yok; H14 kayitlari atlandi")
        return
    S = json.loads(P.read_text(encoding="utf-8"))
    assert not S["eksik"], S["eksik"]
    src, kart = rel(P), rel(DWS / "preregistration" / "hypotheses" / "H14.md")
    ortak = dict(eksen="ayarli (H14 kapasite, yalniz dogrulama)", kart="H14", split="validation")
    for kol in KOLLAR:
        r = S["kollar"][kol]
        for i, run in enumerate(r["kosumlar"]):
            m = done(run)["metrics"]
            assert m["n_param"] == r["n_param"] == 2627 * r["d"] and m["valid_recall@10"] == r["valid_recall@10"]["seed"][i], (kol, run)
        rec(f"C.kapasite.{kol}.n_param", "n_param", kol, r["n_param"], "parametre", src, f"kollar.{kol}.n_param (= 2627*d, .done assert)",
            run_ids=r["kosumlar"], **ortak)
        for met, kisa in MET.items():
            M = r[met]
            rec(f"H14.{kol}.{kisa}.ort", kisa, kol, round(M["ort"], 6), "", src, f"kollar.{kol}.{met}.ort", std=round(M["std"], 6),
                seed=M["seed"], run_ids=r["kosumlar"], **ortak)
            for yon, ad in (("kap", f"{kol}_eksi_{r['ebeveyn']}"), ("E", f"ease_ayarli_eksi_{kol}")):
                D = M[yon]
                kw = dict(sd=round(D["sd"], 6), ga95=[round(x, 6) for x in D["ga95"]], p_t=D["p_t"], p_tost_0008=D["p_tost_0008"],
                          seed_fark=[round(x, 6) for x in D["seed_fark"]], yon_pozitif=D["yon_pozitif"], test="eslestirilmis t, iki yonlu, n=5")
                if "p_holm8" in D:
                    kw["p_holm_kapasite8"] = D["p_holm8"]
                rec(f"H14.esl.{ad}.{kisa}.fark", f"{kisa}_fark", ad, round(D["fark"], 6), "", src, f"kollar.{kol}.{met}.{yon}", **kw, **ortak)
        rec(f"H14.{kol}.etiket", "karar_etiketi", kol, f"{r['E_etiket']} / {r['K_etiket']}", "", src + ";" + kart,
            f"kollar.{kol}.E_etiket, K_etiket (H14.md oldurme kurali alt etiketleri)", dayanikli=r["dayanikli"], kirmizi_bayrak=r["kirmizi_bayrak"],
            best_epoch=r["best_epoch"], epoch_sayisi=r["epoch_sayisi"], tavan_bayragi=r["tavan_bayragi"],
            epoch_tren_ort_sn=round(r["epoch_tren_ort_sn"], 3), sure_sn_ort=round(r["sure_sn_ort"], 1), **ortak)
    rec("H14.genel_karar", "on_kayitli_karar", "EASE^R vs kapasite kollari", S["genel_karar"], "", src + ";" + kart,
        "genel_karar (dayanikli <=> dort kolda Delta_E >= +0.008 ve p_E < .05 ve tavan asilmadi)",
        dayanikli_kollar=[k for k in KOLLAR if S["kollar"][k]["dayanikli"]], mekanik_ihlal=S["mekanik_ihlal"], bpr_d512_kosulu=S["bpr_d512_kosulu"],
        **ortak)
    # son hakem turu ekleri (DWS scripts/h14_ek_analiz.py -> sonuclar/h14-ek.json; hata_analizi.py --cikti h14)
    PE = DWS / "results" / "h14-ek.json"
    X = json.loads(PE.read_text(encoding="utf-8")); se = rel(PE)
    for kol, y in X["yuvarlanmamis_delta_E"].items():
        assert abs(y["fark_kayitli"] - S["kollar"][kol]["valid_recall@10"]["E"]["fark"]) < 1e-12
        rec(f"H14.esl.ease_ayarli_eksi_{kol}.recall@10.fark_yuvarlanmamis", "recall@10_fark", f"ease_ayarli_eksi_{kol}", round(y["fark_yuvarlanmamis"], 6), "",
            se, f"yuvarlanmamis_delta_E.{kol} (per_user_valid.csv kullanici ortalamasi, 6 ondalik)", p_t=y["p_t"], esik_ustu=y["esik_ustu"],
            metric_decimal_place=X["metric_decimal_place"], **ortak)
    kq = X["kuyruk"]
    rec("C.kuyruk.tur6-kapasite.sure_toplam", "kuyruk_suresi", "tur6-kapasite", round(kq["tur6-kapasite"]["sure_sn"] / 3600, 4), "kosum-saat", se,
        "kuyruk.tur6-kapasite (10 tamam satir .done sure_sn toplami; durdurulan satir haric)", tamam_satir=kq["tur6-kapasite"]["tamam_satir"], sure_sn=kq["tur6-kapasite"]["sure_sn"],
        durdurulan=kq["tur6-kapasite"]["durdurulan"], neden="Claude Code bellek baskisi biçicisi (oturum bosta); satir yeni kuyrukta ayni komutla yeniden kosuldu", **ortak)
    rec("C.kuyruk.tur6-kapasite-devam.sure_toplam", "kuyruk_suresi", "tur6-kapasite-devam", round(kq["tur6-kapasite-devam"]["sure_sn"] / 3600, 4), "kosum-saat",
        rel(DWS / "runs" / "kuyruklar" / "tur6-kapasite-devam.KUYRUK.done"), "sure_sn", satir=24, sure_sn=kq["tur6-kapasite-devam"]["sure_sn"], **ortak)
    rec("C.kuyruk.h14_toplam", "kuyruk_suresi_toplam", "H14", kq["toplam_koşum_saat"], "kosum-saat", se, "kuyruk.toplam_koşum_saat",
        kaynak_idler=["C.kuyruk.tur6-kapasite.sure_toplam", "C.kuyruk.tur6-kapasite-devam.sure_toplam"], **ortak)
    # durdurulan satır X.elenen.20261014-232029_ease-ayarli_s2021 olarak build_evidence.py ELENEN akışında zaten kayıtlı
    rec("H14.best_epoch_medyan", "best_epoch_medyan", "H14 kollari ve ebeveynler", X["best_epoch_medyan"], "epoch", se, "best_epoch_medyan", **ortak)
    rec("H.H14.beklenti", "on_kayitli_beklenen_aralik", "Delta_kap R@10", {k: v["aralik"] for k, v in X["beklenti_kap"].items()}, "", kart + ";" + se,
        "H14.md 'Beklenen etki' satiri; beklenti_kap", icinde={k: v["icinde"] for k, v in X["beklenti_kap"].items()}, **ortak)
    for kol, d in X["kirilim_d256"].items():
        for olc, v in d.items():
            rec(f"KR14.esl.{kol}_eksi_ebeveyn.{olc}", olc, kol, round(v["fark"], 6), "", rel(DWS / "results" / "h14-kirilim-seed.csv") + ";" + se,
                f"kirilim_d256.{kol}.{olc} (hata_analizi.py --cikti h14)", kol_ort=round(v["kol_ort"], 6), ebeveyn_ort=round(v["ebeveyn_ort"], 6),
                p_t=v["p_t"], yon_pozitif=v["yon_pozitif"], kesif="on-kayitli ikincil (H14.md Yan etkiler), karara girmez", **ortak)
    for v, M in S["mekanik"].items():
        rec(f"H14.mekanik.{v}.tekrar_farki", "tekrar_farki_recall@10", v, round(M["fark"], 6), "", src, f"mekanik.{v}",
            ozgun_ort=M["ozgun_ort"], tur6_ort=M["tur6_ort"], ihlal=M["ihlal"], run_ids=M["kosumlar"], **ortak)
