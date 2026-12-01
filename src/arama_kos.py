# -*- coding: utf-8 -*-
"""K4b AYARLI EKSEN — eşit bütçeli hiperparametre araması (kartlar H07–H10; scripts/configs/arama/arama_protokolu.json).

Rakip koduna DOKUNMAZ. RecBole HyperTuning / quick_start.objective_function KULLANILMAZ (test kümesini
değerlendirir, early_stop=10 ile aramayı keser). Bunun yerine:
  * hyperopt fmin + functools.partial(tpe.suggest, n_startup_jobs=<protokol>) + rstate=default_rng(<protokol>)
  * early_stop_fn=None  →  max_evals TAM koşulur (gerçekleşen deneme sayısı denetlenir, ≠ → rc=6)
  * amaç fonksiyonu = scripts/rakip_kos.py'nin fonksiyonları (konfig_olustur → egit_ve_kopru), seed 2019
    split'inde, valid_metric + epoch tavanı protokolden. YALNIZ valid Recall@10 döner; test DEĞERLENDİRİLMEZ
    (egit_ve_kopru(test_kilidi_ac=False) + her deneme ve üst düzey metrics.json'da test_ anahtarı denetimi → rc=8).
  * Veri seti / split / dataloader'lar BİR KEZ kurulur (create_dataset + data_preparation + split parmak izi)
    ve denemeler arasında yeniden kullanılır. Taze bir rakip_kos.py koşumuyla eşdeğerlik için her denemede:
    yeni Config (deneme hp'leri) → init_seed → dataloader torch.Generator'ları manual_seed(seed) ile sıfırlanır
    → egit_ve_kopru (orada ikinci init_seed → model → get_flops → fit; rakip_kos ile aynı sıra).
    Eşdeğerlik dumanla doğrulanır (varyantlar/bpr-ayarli/README.md: deneme metrikleri = taze koşum).

Seed-2019 split kaydı: data/splits/ml-100k_RS811_RO_user_seed2019.json yoksa, öbür seed'lerin kaydıyla AYNI
yöntemle (veri_denetim.build("BPR", {"seed": 2019}) + parmak_izi + leakage) yazılır; ikili çakışma ≠ 0 → rc=3.
Sonra aramanın kendi split'i bu kayda karşı rakip_kos.veri_kur(split_dogrulama="zorunlu") ile sınanır.

Kullanım (kuyruk satırı; şef başlatır):
  PY scripts/arama_kos.py --model BPR --hyper bpr.hyper --run-dir {RUN_DIR} [--deneme-siniri-dk 10 --deneme-asiminda dur]
Duman (foreground, 20'lik bütçeye sayılmaz; en_iyi.json "duman": true → kuyruk_uret.py reddeder):
  PY scripts/arama_kos.py --model ItemKNN --hyper itemknn.hyper --run-dir <dir> --duman --max-evals 3
  PY scripts/arama_kos.py --model BPR --hyper bpr.hyper --run-dir <dir> --duman --max-evals 2 --epoch-tavani 5

Çıktılar ({RUN_DIR}):
  denemeler.jsonl  her deneme: deneme_no, hp, valid_recall@10, valid_ndcg@10, epoch_sayisi, best_epoch, kesik, süre, hata
  denemeler/dNN/   her deneme normal bir koşum dizini (metrics.json, progress.jsonl, per_user_valid.csv, ...)
  en_iyi.json      parametreler (seçilen hp) + gerçekleşen/benzersiz/kesik/başarısız deneme, en_iyi_deneme_no,
                   s2019 skor, protokol/uzay sha256, sürümler, deneme_listesi (protokol 'kayit' alanı)
  metrics.json     kosum.py sözleşmesi: valid_recall@10 (= en iyi deneme), gerceklesen_deneme, arama_sure_sn, ...; test_ YOK
  progress.json    {"adim": global epoch sayacı, "deneme": n, ...} — atomik (rakip_kos.atomik_json, WinError 5'e dayanıklı)
Kesinti sonrası: --devam <önceki RUN_DIR> (aynı rstate ile baştan oynatılır, biten denemeler önbellekten; hp eşleşmezse HATA).
Çıkış kodları: 0 tamam · 3 split kaydı/sızıntı · 5 deneme süre sınırı aşıldı (--deneme-asiminda dur) ·
               6 gerçekleşen deneme ≠ max_evals · 7 en iyi skor kart aralığı dışında (İNCELE) · 8 test_ anahtarı (M4 İHLAL)
"""
import argparse
import ast
import gc
import hashlib
import json
import logging
import os
import re
import shutil
import sys
import time
from datetime import datetime
from functools import partial
from pathlib import Path

sys.dont_write_bytecode = True
WS = Path(__file__).resolve().parents[1]
ARAMA = WS / "preregistration" / "search_protocol"
sys.path.insert(0, str(WS / "src"))

import rakip_kos as RK  # noqa: E402  (aynı köprü: atomik_json, konfig_olustur, veri_kur, egit_ve_kopru)

DATASET = "ml-100k"
TABAN_KONFIG = "varsayilan.yaml"


class DenemeSuresiAsildi(Exception):
    pass


class AramaDurdu(Exception):
    pass


def sha(yol: Path):
    return hashlib.sha256(yol.read_bytes()).hexdigest()[:16]


def protokol_oku(yol: Path):
    P = json.loads(yol.read_text(encoding="utf-8"))
    m = re.search(r"n_startup_jobs\s*=\s*(\d+)", P["algo"])
    r = re.search(r"default_rng\((\d+)\)", P["rstate"])
    if not (m and r):
        raise SystemExit(f"HATA: protokolde n_startup_jobs / rstate çözülemedi: {yol}")
    if TABAN_KONFIG not in P["sabit_konfig"]["taban"]:
        raise SystemExit(f"HATA: protokol tabanı {P['sabit_konfig']['taban']!r}; arama_kos.py {TABAN_KONFIG} bekliyor")
    if "DEVRE DIŞI" not in P.get("early_stop", ""):
        raise SystemExit("HATA: protokolde early_stop DEVRE DIŞI değil; bu betik yalnız early_stop_fn=None uygular")
    return {"max_evals": int(P["max_evals"]), "n_startup_jobs": int(m.group(1)), "rstate": int(r.group(1)),
            "seed": int(P["arama_seed_split"]), "epoch_tavani": int(P["arama_epoch_tavani"]),
            "sabit_override": dict(P["sabit_konfig"]["override"])}


def uzay_oku(yol: Path):
    """RecBole .hyper biçimi: '<ad> <tür> <değerler>' (loguniform low,high · uniform low,high · choice [..])."""
    from hyperopt import hp
    uzay, ham = {}, []
    for satir in yol.read_text(encoding="utf-8").splitlines():
        satir = satir.strip()
        if not satir or satir.startswith("#"):
            continue
        ad, tur, deger = satir.split(" ", 2)
        deger = deger.strip()
        if tur == "loguniform":
            lo, hi = (float(x) for x in deger.split(","))
            uzay[ad] = hp.loguniform(ad, lo, hi)
        elif tur == "uniform":
            lo, hi = (float(x) for x in deger.split(","))
            uzay[ad] = hp.uniform(ad, lo, hi)
        elif tur == "choice":
            uzay[ad] = hp.choice(ad, ast.literal_eval(deger))
        else:
            raise SystemExit(f"HATA: desteklenmeyen uzay türü {tur!r} ({yol.name})")
        ham.append({"ad": ad, "tur": tur, "deger": deger})
    return uzay, ham


def hp_normal(hp_degerleri):
    """hyperopt değerleri → JSON/RecBole tipleri. Metin seçenekler ('[64,32,16]') --set gibi YAML'la çözülür."""
    import numpy as np
    out = {}
    for k, v in sorted(hp_degerleri.items()):
        if isinstance(v, np.integer):
            v = int(v)
        elif isinstance(v, np.floating):
            v = float(v)
        elif isinstance(v, str):
            v = RK.deger_coz(v)
        elif isinstance(v, tuple):
            v = list(v)
        out[k] = v
    return out


def split_kaydi_2019(seed, logger_seviyesi):
    """Öbür seed kayıtlarıyla aynı yöntem (veri_denetim.build + save_split) + ikili sızıntı denetimi."""
    import veri_denetim as VD
    ad = f"{DATASET}_RS811_RO_user_seed{seed}"
    yol = VD.SPLITS / f"{ad}.json"
    if yol.exists():
        return {"kayit": yol.name, "yeni": False}
    cfg, _, parts, fp = VD.build("BPR", {"seed": seed})
    lk = VD.leakage(parts, VD.raw_ts())
    cak = lk["cift_cakisma"]
    logging.getLogger().setLevel(logger_seviyesi)
    if any(cak.values()):
        print(f"HATA: seed {seed} split'inde ikili çakışma var: {cak} — kayıt yazılmadı")
        return None
    VD.save_split(ad, cfg, parts, fp, {
        "uyari": "ayarlı eksen ARAMA split'i (arama_protokolu.json arama_seed_split); scripts/arama_kos.py yazdı",
        "sizinti_cift_cakisma": cak,
        "boyutlar": [len(parts["train"]), len(parts["valid"]), len(parts["test"])],
        "test_once_orani_RO": lk["test_vs_train"]["oran_once"],
        "yazilma": datetime.now().isoformat(timespec="seconds")})
    return {"kayit": yol.name, "yeni": True, "sizinti_cift_cakisma": cak}


def test_anahtari_var(d):
    return any(str(k).startswith("test_") for k in d)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--model", required=True)
    p.add_argument("--hyper", required=True, help="scripts/configs/arama/ altında .hyper adı ya da mutlak yol")
    p.add_argument("--run-dir", required=True)
    p.add_argument("--protokol", default=str(ARAMA / "arama_protokolu.json"),
                   help="arama protokolü (değişiklik = -v2.json + gerekçe; varsayılan v1)")
    p.add_argument("--duman", action="store_true",
                   help="duman: --max-evals/--epoch-tavani protokolden sapabilir; en_iyi.json 'duman': true (doğrulamaya girmez)")
    p.add_argument("--max-evals", type=int, default=None, help="YALNIZ --duman ile (protokol değeri dışında)")
    p.add_argument("--epoch-tavani", type=int, default=None, help="YALNIZ --duman ile (protokol değeri dışında)")
    p.add_argument("--deneme-siniri-dk", type=float, default=None, help="kart: tek deneme süre sınırı")
    p.add_argument("--deneme-asiminda", choices=["dur", "basarisiz"], default="dur",
                   help="dur: arama rc=5 ile durur (H07/H08/H09) · basarisiz: deneme sayılır, skor=0, devam (H10)")
    p.add_argument("--en-iyi-aralik", type=float, nargs=2, default=[0.10, 0.28], metavar=("ALT", "UST"),
                   help="kart arama kapısı: en iyi s2019 R@10 ∉ [ALT, UST] → rc=7 İNCELE (duman'da uygulanmaz)")
    p.add_argument("--toplam-uyari-sa", type=float, default=None,
                   help="kart: arama toplamı bu saati aşınca 'BUTCE-ASILDI' bayrağı (progress/en_iyi/metrics) — "
                        "arama KESİLMEZ, kalan denemeler tamamlanır (H09 3.5 sa, H10 6.0 sa). Sert sınır = kuyruk zaman sınırı")
    p.add_argument("--devam", default=None, metavar="ONCEKI_RUN_DIR",
                   help="kesilmiş aramayı sürdür: aynı rstate ile fmin baştan oynatılır; önceki denemeler.jsonl'daki "
                        "denemeler hp birebir eşleşirse yeniden koşulmaz (dizinleri kopyalanır) → kesintisiz aramayla aynı öneri dizisi")
    a = p.parse_args()

    t_bas = time.time()
    rd = Path(a.run_dir).resolve()
    rd.mkdir(parents=True, exist_ok=True)
    prot_yol = Path(a.protokol).resolve()
    hyper_yol = Path(a.hyper) if Path(a.hyper).is_absolute() else ARAMA / a.hyper
    P = protokol_oku(prot_yol)
    if not a.duman and (a.max_evals not in (None, P["max_evals"]) or a.epoch_tavani not in (None, P["epoch_tavani"])):
        raise SystemExit("HATA: max_evals / epoch tavanı protokolden yalnız --duman ile sapabilir (kullanıcı kararı: 20 deneme)")
    max_evals = a.max_evals or P["max_evals"]
    tavan = a.epoch_tavani or P["epoch_tavani"]
    seed = P["seed"]
    sabit = dict(P["sabit_override"])          # {"valid_metric": "Recall@10"}
    sabit["epochs"] = tavan                     # kart: --set valid_metric=Recall@10 --set epochs=200 (+ hp)

    import numpy as np
    import hyperopt
    import recbole
    import torch
    from hyperopt import STATUS_OK, Trials, fmin, tpe
    from recbole.utils import init_logger, init_seed

    uzay, uzay_ham = uzay_oku(hyper_yol)

    _lvl = logging.getLogger().level
    import veri_denetim  # noqa: F401  (import kök logger seviyesini ERROR yapar → geri al)
    logging.getLogger().setLevel(_lvl)

    os.chdir(rd)
    split_bilgi = split_kaydi_2019(seed, _lvl)
    if split_bilgi is None:
        return 3

    cfg_yol = RK.cfg_yolu(TABAN_KONFIG)
    config0 = RK.konfig_olustur(a.model, DATASET, cfg_yol, seed, rd, sabit)
    init_seed(config0["seed"], config0["reproducibility"])
    init_logger(config0)
    logger = logging.getLogger()
    logger.info(sys.argv)
    logger.info(config0)
    (rd / "recbole_config.txt").write_text(str(config0), encoding="utf-8")
    veri = RK.veri_kur(config0, DATASET, seed, rd, "zorunlu", logger)
    if isinstance(veri, int):
        return veri
    varsayilan_hp = hp_normal({k: config0[k] for k in uzay})

    denemeler = []
    durum = {"adim": 0, "en_iyi": None, "t_deneme": None, "butce_asildi": False}
    onbellek = []  # --devam: önceki aramanın TAMAMLANMIŞ denemeleri (sıra = deneme_no)
    if a.devam:
        onceki = Path(a.devam).resolve()
        for satir in (onceki / "denemeler.jsonl").read_text(encoding="utf-8").splitlines():
            if satir.strip():
                d = json.loads(satir)
                if str(d.get("hata") or "").startswith("SURE") and a.deneme_asiminda == "dur":
                    break  # durdurucu deneme yeniden koşulur
                onbellek.append((onceki, d))
        logger.info(f"--devam {onceki}: {len(onbellek)} deneme yeniden oynatılacak")

    def ust_progress(ek):
        pr = {"adim": durum["adim"], "deneme": len(denemeler) + (0 if ek.get("bitti") else 1),
              "max_evals": max_evals, "en_iyi_valid_recall@10": durum["en_iyi"],
              "gecen_sn": round(time.time() - t_bas, 1), "zaman": datetime.now().isoformat(timespec="seconds")}
        pr.update({k: v for k, v in ek.items() if k != "bitti"})
        RK.atomik_json(rd / "progress.json", pr, zorunlu=False)

    def cb(pr):
        durum["adim"] += 1
        ek = {"deneme_epoch": pr["epoch"], "deneme_valid_recall@10": pr.get("valid_recall@10")}
        if isinstance(pr.get("loss"), float) and np.isfinite(pr["loss"]):
            ek["deneme_loss"] = pr["loss"]
        if a.toplam_uyari_sa and not durum["butce_asildi"] and time.time() - t_bas > a.toplam_uyari_sa * 3600:
            durum["butce_asildi"] = True
            print(f"BUTCE-ASILDI arama {a.model}: {a.toplam_uyari_sa} sa aşıldı (deneme {len(denemeler) + 1}); "
                  f"kart gereği kalan denemeler tamamlanıyor — şefe bildir", flush=True)
            logger.warning(f"BUTCE-ASILDI {a.toplam_uyari_sa} sa")
        if durum["butce_asildi"]:
            ek["butce_asildi"] = 1
        ust_progress(ek)
        if a.deneme_siniri_dk and time.time() - durum["t_deneme"] > a.deneme_siniri_dk * 60:
            raise DenemeSuresiAsildi(f"deneme {len(denemeler) + 1}: {a.deneme_siniri_dk} dk sınırı aşıldı "
                                     f"(epoch {pr['epoch']})")

    def amac(hp_degerleri):
        n = len(denemeler) + 1
        td = rd / "denemeler" / f"d{n:02d}"
        prm = hp_normal(hp_degerleri)
        if n <= len(onbellek):  # --devam: deterministik yeniden oynatma
            onceki, d = onbellek[n - 1]
            if d["deneme_no"] != n or d["hp"] != prm:
                raise AssertionError(f"--devam: deneme {n} hp eşleşmedi ({d['hp']} != {prm}); rstate/uzay/protokol farklı")
            shutil.copytree(onceki / d["dizin"], td, dirs_exist_ok=True)
            d = dict(d, devam_kaynagi=onceki.name)
            denemeler.append(d)
            with open(rd / "denemeler.jsonl", "a", encoding="utf-8") as f:
                f.write(json.dumps(d, ensure_ascii=False) + "\n")
            skor = d["valid_recall@10"] if d["valid_recall@10"] is not None else 0.0
            durum["en_iyi"] = skor if durum["en_iyi"] is None else max(durum["en_iyi"], skor)
            logger.info(f"=== ARAMA {a.model} deneme {n}: ÖNBELLEK ({onceki.name}) valid_recall@10={skor}")
            return {"loss": -skor, "status": STATUS_OK}
        td.mkdir(parents=True, exist_ok=True)
        override = dict(sabit)
        override.update(prm)
        kayit = {"deneme_no": n, "hp": prm, "dizin": f"denemeler/d{n:02d}", "valid_recall@10": None,
                 "hata": None, "basla": datetime.now().isoformat(timespec="seconds")}
        durum["t_deneme"] = time.time()
        ust_progress({"deneme_hp": prm})
        logger.info(f"=== ARAMA {a.model} deneme {n}/{max_evals}: {prm}")
        m = None
        try:
            cfg_t = RK.konfig_olustur(a.model, DATASET, cfg_yol, seed, td, override)
            init_seed(cfg_t["seed"], cfg_t["reproducibility"])          # taze koşumun ilk init_seed'i
            for dl in (veri["train"], veri["valid"], veri["test"]):   # taze dataloader eşdeğeri (karıştırma RNG'si)
                dl.generator.manual_seed(cfg_t["seed"])
            (td / "recbole_config.txt").write_text(str(cfg_t), encoding="utf-8")
            m, tutarsiz = RK.egit_ve_kopru(cfg_t, veri, td, logger, seed, cfg_yol.name, override,
                                           test_kilidi_ac=False, ilerleme_cb=cb)
            m.pop("_deg_sure", None)
            if test_anahtari_var(m):
                raise AssertionError("deneme metrics.json'da test_ anahtarı (M4)")
            m.update({"arama_deneme_no": n, "arama_model": a.model, "arama_seed": seed})
            RK.atomik_json(td / "metrics.json", m)
            if tutarsiz:
                kayit["hata"] = "kopru tutarsiz: " + "; ".join(tutarsiz)
            else:
                kayit["valid_recall@10"] = float(m["valid_recall@10"])
        except DenemeSuresiAsildi as e:
            kayit["hata"] = f"SURE: {e}"
            if a.deneme_asiminda == "dur":
                kayit["sure_sn"] = round(time.time() - durum["t_deneme"], 1)
                denemeler.append(kayit)
                raise AramaDurdu(str(e))
        except AssertionError:
            raise
        except Exception as e:  # ıraksama (RecBole 'Training loss is nan') vb.: deneme sayılır, skor 0
            kayit["hata"] = f"{type(e).__name__}: {e}"
            logger.exception(f"deneme {n} hata")
        sure = round(time.time() - durum["t_deneme"], 1)
        if m is not None:
            kayit.update({k: m.get(k) for k in ("valid_ndcg@10", "valid_mrr@10", "epoch_sayisi", "best_epoch",
                                                 "egitim_sure_sn", "n_param", "kopru_tutarli")})
            kayit["kesik"] = bool(a.model != "ItemKNN" and m.get("epoch_sayisi") == tavan
                                  and (m.get("best_epoch") or 0) >= tavan - 10)
        kayit["sure_sn"] = sure
        skor = kayit["valid_recall@10"] if kayit["valid_recall@10"] is not None else 0.0
        denemeler.append(kayit)
        with open(rd / "denemeler.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(kayit, ensure_ascii=False) + "\n")
        if durum["en_iyi"] is None or skor > durum["en_iyi"]:
            durum["en_iyi"] = skor
        ust_progress({"son_deneme_valid_recall@10": skor, "bitti": True})
        logger.info(f"=== ARAMA {a.model} deneme {n}: valid_recall@10={skor} sure={sure}s hata={kayit['hata']}")
        gc.collect()
        return {"loss": -skor, "status": STATUS_OK}

    trials = Trials()
    rc = 0
    durma_nedeni = None
    try:
        fmin(amac, uzay, algo=partial(tpe.suggest, n_startup_jobs=P["n_startup_jobs"]), max_evals=max_evals,
             trials=trials, rstate=np.random.default_rng(P["rstate"]), early_stop_fn=None,
             show_progressbar=False)
    except AramaDurdu as e:
        rc, durma_nedeni = 5, str(e)
        with open(rd / "denemeler.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(denemeler[-1], ensure_ascii=False) + "\n")
    arama_sure = round(time.time() - t_bas, 1)

    gecerli = [d for d in denemeler if d["valid_recall@10"] is not None]
    gerceklesen = len(denemeler)
    if not gecerli:
        print("HATA: geçerli deneme yok")
        RK.atomik_json(rd / "en_iyi.json", {"model": a.model, "gerceklesen_deneme": gerceklesen, "parametreler": None,
                                             "durma_nedeni": durma_nedeni, "deneme_listesi": denemeler})
        return rc or 6
    en_iyi = max(gecerli, key=lambda d: (d["valid_recall@10"], -d["deneme_no"]))  # eşitlikte küçük deneme_no
    benzersiz = len({json.dumps(d["hp"], sort_keys=True) for d in denemeler})
    kesik = sum(1 for d in denemeler if d.get("kesik"))
    basarisiz = sum(1 for d in denemeler if d["hata"])
    m_best = json.loads((rd / en_iyi["dizin"] / "metrics.json").read_text(encoding="utf-8"))
    prm = en_iyi["hp"]
    ayni = all(prm[k] == varsayilan_hp[k] for k in prm)

    en_iyi_json = {
        "model": a.model, "parametreler": prm, "varsayilan_parametreler": varsayilan_hp,
        "varsayilan_ile_ayni": ayni,
        "gerceklesen_deneme": gerceklesen, "max_evals": max_evals, "benzersiz_konfig": benzersiz,
        "kesik_deneme": kesik, "basarisiz_deneme": basarisiz, "en_iyi_deneme_no": en_iyi["deneme_no"],
        "s2019_valid_recall@10": en_iyi["valid_recall@10"], "arama_seed": seed,
        "arama_run_id": rd.name, "duman": bool(a.duman), "durma_nedeni": durma_nedeni,
        "butce_asildi": durum["butce_asildi"], "toplam_uyari_sa": a.toplam_uyari_sa,
        "devam_kaynagi": Path(a.devam).name if a.devam else None,
        "devam_onbellek_deneme": sum(1 for d in denemeler if d.get("devam_kaynagi")),
        "sabit_override": sabit, "epoch_tavani": tavan, "n_startup_jobs": P["n_startup_jobs"],
        "rstate": f"numpy.random.default_rng({P['rstate']})", "early_stop_fn": None,
        "protokol": prot_yol.as_posix(), "protokol_sha256": sha(prot_yol),
        "uzay": hyper_yol.as_posix(), "uzay_sha256": sha(hyper_yol), "uzay_tanimi": uzay_ham,
        "split": split_bilgi, "arama_sure_sn": arama_sure,
        "surumler": {"hyperopt": hyperopt.__version__, "recbole": recbole.__version__, "torch": torch.__version__,
                     "numpy": np.__version__, "python": sys.version.split()[0]},
        "deneme_listesi": [{k: d.get(k) for k in ("deneme_no", "hp", "valid_recall@10", "epoch_sayisi", "best_epoch",
                                                  "kesik", "sure_sn", "hata", "dizin")} for d in denemeler],
    }
    RK.atomik_json(rd / "en_iyi.json", en_iyi_json)

    metrics = {k: m_best[k] for k in ("valid_recall@10", "valid_ndcg@10", "valid_mrr@10", "valid_hit@10",
                                       "valid_precision@10")}
    metrics.update({
        "valid_metric": m_best["valid_metric"],
        "gerceklesen_deneme": gerceklesen, "arama_deneme_sayisi": gerceklesen, "max_evals": max_evals,
        "benzersiz_konfig": benzersiz, "kesik_deneme": kesik, "basarisiz_deneme": basarisiz,
        "en_iyi_deneme_no": en_iyi["deneme_no"], "arama_seed": seed, "epoch_tavani": tavan,
        "n_startup_jobs": P["n_startup_jobs"], "varsayilan_ile_ayni": 1 if ayni else 0,
        "arama_sure_sn": arama_sure, "egitim_sure_sn": arama_sure,
        "deneme_sure_ort_sn": round(float(np.mean([d["sure_sn"] for d in denemeler])), 1),
        "n_param": m_best["n_param"], "param_sayisi": m_best["param_sayisi"],
        "split_parmak_izi": m_best["split_parmak_izi"], "split_eslesti": m_best["split_eslesti"],
        "kopru_tutarli": 1 if all(d.get("kopru_tutarli") == 1 for d in gecerli) else 0,
        "recbole_surum": recbole.__version__, "hyperopt_surum": hyperopt.__version__,
        "seed": seed, "model": a.model, "konfig": TABAN_KONFIG, "secilen_hp": json.dumps(prm, ensure_ascii=False),
        "cihaz": m_best["cihaz"], "duman": 1 if a.duman else 0, "butce_asildi": 1 if durum["butce_asildi"] else 0,
        "alt_grup": m_best["alt_grup"],
    })
    if test_anahtari_var(metrics) or any(test_anahtari_var(json.loads((rd / d["dizin"] / "metrics.json").read_text(
            encoding="utf-8"))) for d in gecerli):
        print("HATA: test_ anahtarı bulundu (M4 İHLAL)")
        return 8
    RK.atomik_json(rd / "metrics.json", metrics)
    ust_progress({"bitti": True, "durum": "BITTI"})
    print(json.dumps({k: v for k, v in metrics.items() if k != "alt_grup"}, ensure_ascii=False))

    if rc:
        print(f"DURDU: {durma_nedeni}")
        return rc
    if gerceklesen != max_evals:
        print(f"HATA: gerçekleşen deneme {gerceklesen} ≠ max_evals {max_evals} → arama geçersiz (İNCELE)")
        return 6
    if not a.duman and not (a.en_iyi_aralik[0] <= en_iyi["valid_recall@10"] <= a.en_iyi_aralik[1]):
        print(f"İNCELE: en iyi s2019 R@10 {en_iyi['valid_recall@10']} ∉ {a.en_iyi_aralik} (kart arama kapısı)")
        return 7
    return 0


if __name__ == "__main__":
    sys.exit(main())
