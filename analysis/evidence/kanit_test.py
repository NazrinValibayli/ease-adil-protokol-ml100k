# -*- coding: utf-8 -*-
"""K5 test kayıtları (TE.*) — build_evidence.py §i.8 tarafından çağrılır.

Sözleşme:
  * Kuyruk `kuyruk/k5-test.jsonl`: 8 varyant (<model>-{varsayilan,ayarli}-test, model ∈ {bpr, itemknn, neumf, lightgcn}) × 5 tohum;
    her satırda `ebeveyn` = valid metrikleri bit-bit tekrar edilmesi gereken doğrulama koşumu.
  * `durum()` test SAYISI okumaz; yalnız kaç koşumun bittiğini (rc=0 + metrics.json + test_kilidi=ACIK) sayar.
  * `kayitlar()` YALNIZ 40/40 tamamken çağrılır (kısmi veriyle TE.* ve test tablosu üretilmez). Her test koşumu için
    valid metrikleri (valid_{recall,ndcg,mrr,hit,precision}@10, best_epoch, epoch_sayisi) hem kuyruktaki ebeveynle hem de
    kanıt defterinde o hücre için kullanılan doğrulama koşumuyla BİT-BİT eşit olmalı (assert) — test açılışı aynı modeli
    yeniden eğitir; farklı bir model test edilmiş olamaz.
  * Eşleştirilmiş kıyas referansı, eksen içi DOĞRULAMA en iyisidir (EK.<eksen>.<metrik>.referans); teste bakılarak seçilmez.
"""
import glob
import json
from pathlib import Path

import numpy as np
from scipy import stats

MODELLER = ["bpr", "itemknn", "neumf", "lightgcn"]
EKSENLER = ["varsayilan", "ayarli"]
VALID_ALAN = ["valid_recall@10", "valid_ndcg@10", "valid_mrr@10", "valid_hit@10", "valid_precision@10", "best_epoch", "epoch_sayisi"]
VALID_ZORUNLU = ["valid_recall@10", "valid_ndcg@10", "valid_mrr@10", "valid_hit@10", "best_epoch", "epoch_sayisi"]
TEST_METR = ["test_recall@10", "test_ndcg@10", "test_mrr@10", "test_hit@10"]


def _done(runs_dir, run):
    return json.loads((Path(runs_dir) / run / ".done").read_text(encoding="utf-8"))


def _r6(x):
    return None if x is None else float(round(float(x), 6))


def _sig(x, n=4):
    return float(f"{float(x):.{n}g}")


def kisa(mod, eks):
    return mod if eks == "varsayilan" else f"{mod}_ayarli"


def durum(runs_dir, kuyruk, seeds):
    """Test değeri OKUMADAN tamamlanma durumu."""
    runs_dir, kuyruk = Path(runs_dir), Path(kuyruk)
    if not kuyruk.exists():
        return {"tamam": False, "n": 0, "beklenen": 0, "ozet": "k5-test kuyrugu yok", "secilen": {}, "ebeveyn": {}}
    sat = [json.loads(l) for l in kuyruk.read_text(encoding="utf-8").splitlines() if l.strip()]
    ebeveyn = {(d["varyant"], int(d["seed"])): d["ebeveyn"] for d in sat}
    beklenen = {(f"{m}-{e}-test", s) for m in MODELLER for e in EKSENLER for s in seeds}
    assert set(ebeveyn) == beklenen, f"k5-test kuyrugu beklenen 8x5 yapida degil: fazla {set(ebeveyn) - beklenen}, eksik {beklenen - set(ebeveyn)}"
    secilen, eksik = {}, []
    for (var, s) in sorted(beklenen):
        gec = []
        for a in sorted(glob.glob(str(runs_dir / f"*_{var}_s{s}"))):
            d = Path(a)
            if d.name.split("_", 1)[1] != f"{var}_s{s}" or not (d / ".done").exists() or not (d / "metrics.json").exists():
                continue
            dn = json.loads((d / ".done").read_text(encoding="utf-8"))
            if int(dn.get("rc", 1)) == 0 and dn.get("metrics", {}).get("test_kilidi") == "ACIK":
                gec.append(d.name)
        if gec:
            secilen[(var, s)] = gec  # en yeni sonda; birden çoksa kayitlar() bit-bit aynılığı denetler
        else:
            eksik.append(f"{var}/s{s}")
    n = len(secilen)
    return {"tamam": n == len(beklenen), "n": n, "beklenen": len(beklenen), "ozet": f"{n}/{len(beklenen)} kosum tamam" + (f" (eksik: {len(eksik)})" if eksik else ""),
            "secilen": secilen, "ebeveyn": ebeveyn, "eksik": eksik}


def _esles(rec, base, ad, c, e, src, run_ids, eksen, km, seeds):
    d = np.round(np.asarray(c) - np.asarray(e), 6)
    npoz, nsif, nneg = int((d > 0).sum()), int((d == 0).sum()), int((d < 0).sum())
    p = None if np.all(d == d[0]) else float(stats.ttest_rel(c, e).pvalue)
    rec(f"{base}.{km}.fark", f"test_esl_fark_{km}", ad, _r6(d.mean()), "", src, f"metrics.test_{km}: cocuk - referans, ayni seed",
        std=_r6(d.std(ddof=1)), n=len(d), std_anlami="sd_fark", pozitif_seed=npoz, sifir_seed=nsif, negatif_seed=nneg, run_ids=run_ids, eksen=eksen,
        bolum="test")
    rec(f"{base}.{km}.p_t", f"test_esl_t_p_{km}", ad, None if p is None else _sig(p), "", src, f"metrics.test_{km}", n=len(d),
        hesap="scipy.stats.ttest_rel (iki yonlu), seed duzeyi", eksen=eksen, bolum="test", aciklama=("tum farklar ayni -> t tanimsiz" if p is None else None))
    rec(f"{base}.{km}.pozitif_seed_sayisi", "test_fark_pozitif_seed_sayisi", ad, npoz, "seed", src, f"metrics.test_{km}; d>0 (d=0: {nsif}, d<0: {nneg})",
        n=len(d), eksen=eksen, bolum="test")
    if (d != 0).any():
        rec(f"{base}.{km}.p_wilcoxon", f"test_wilcoxon_p_{km}", ad, _sig(stats.wilcoxon(c, e).pvalue), "", src, f"metrics.test_{km}", n=len(d),
            hesap="scipy.stats.wilcoxon (iki yonlu)", not_="n=5'te ulasilabilecek en kucuk p 0.0625", eksen=eksen, bolum="test")
    return d, p


def kayitlar(runs_dir, kuyruk, seeds, test_ref, eksen_ref, rec, rel, model_ad, kisa_ad, dur=None):
    """test_ref: {(model, eksen): [5 doğrulama koşumu, tohum sırasıyla]} (defterde o hücre için kullanılanlar).
    eksen_ref: {(eksen, 'recall@10'|'ndcg@10'): '<model>-<eksen>'} doğrulama referansı."""
    runs_dir = Path(runs_dir)
    dur = dur or durum(runs_dir, kuyruk, seeds)
    assert dur["tamam"], "kismi test verisiyle TE.* uretilmez: " + dur["ozet"]
    ad_ = lambda mod, eks: model_ad[f"{mod}-{eks}"]
    TV = {}
    for mod in MODELLER:
        for eks in EKSENLER:
            var, k = f"{mod}-{eks}-test", kisa(mod, eks)
            runs, vals = [], {m: [] for m in TEST_METR}
            for i, s in enumerate(seeds):
                gec = dur["secilen"][(var, s)]
                run = gec[-1]
                mt = _done(runs_dir, run)["metrics"]
                assert mt["test_kilidi"] == "ACIK" and int(mt["seed"]) == s, (run, mt.get("test_kilidi"), mt.get("seed"))
                for eski in gec[:-1]:  # aynı (varyant, tohum) için birden çok test koşumu: tamamen aynı olmalı
                    me = _done(runs_dir, eski)["metrics"]
                    assert all(me[a] == mt[a] for a in VALID_ZORUNLU + TEST_METR), f"test tekrari bit-bit ayni degil: {eski} vs {run}"
                par = dur["ebeveyn"][(var, s)]
                pm = _done(runs_dir, par)["metrics"]
                ref = test_ref[(mod, eks)][i]
                rm = _done(runs_dir, ref)["metrics"]
                for a in VALID_ALAN:
                    if a not in mt or a not in pm or a not in rm:
                        assert a not in VALID_ZORUNLU, (run, a, "zorunlu valid alani eksik")
                        continue
                    assert mt[a] == pm[a], f"{run}: {a} ebeveynle ({par}) bit-bit ayni degil: {mt[a]} != {pm[a]}"
                    assert mt[a] == rm[a], f"{run}: {a} defter kosumuyla ({ref}) bit-bit ayni degil: {mt[a]} != {rm[a]}"
                for a in ["model", "konfig", "override", "split_parmak_izi"]:
                    if a in mt and a in pm:
                        assert mt[a] == pm[a], f"{run}: {a} ebeveynden farkli ({mt[a]} != {pm[a]})"
                runs.append(run)
                src = rel(runs_dir / run / ".done")
                for m in TEST_METR:
                    vals[m].append(float(mt[m]))
                    rec(f"TE.{k}.{m.replace('test_', '')}.s{s}", m, ad_(mod, eks), mt[m], "", src, f"metrics.{m}", run_ids=[run], seed=s,
                        eksen=f"{eks} (K5 test)", bolum="test", ebeveyn=par)
            srcs = ";".join(rel(runs_dir / r / ".done") for r in runs)
            rec(f"TE.{k}.valid_eslesme_maxfark", "test_kosumu_valid_metrikleri_ebeveynle_max_fark", ad_(mod, eks), 0.0, "", srcs,
                f"metrics.{{{','.join(VALID_ALAN)}}} vs ebeveyn ve defter kosumu (assert ==)", n=len(seeds), run_ids=runs,
                ebeveynler=[dur["ebeveyn"][(var, s)] for s in seeds], defter_kosumlari=list(test_ref[(mod, eks)]), eksen=f"{eks} (K5 test)", bolum="test")
            for m in TEST_METR:
                a = np.array(vals[m])
                rec(f"TE.{k}.{m.replace('test_', '')}.ort", m, ad_(mod, eks), _r6(a.mean()), "", srcs, f"metrics.{m}, n={len(a)} seed ortalamasi",
                    std=_r6(a.std(ddof=1)), n=len(a), run_ids=runs, eksen=f"{eks} (K5 test)", bolum="test", hesap="ort, std(ddof=1)")
            TV[(mod, eks)] = (runs, vals)
    # eksen içi: doğrulama referansına karşı eşleştirilmiş (test metriği)
    for eks in EKSENLER:
        for km in ["recall@10", "ndcg@10"]:
            refvar = eksen_ref[(eks, km)]
            refmod = refvar.rsplit("-", 1)[0]
            assert refvar == f"{refmod}-{eks}"
            rk = kisa(refmod, eks)
            rruns, rvals = TV[(refmod, eks)]
            for mod in MODELLER:
                if mod == refmod:
                    continue
                runs, vals = TV[(mod, eks)]
                src = ";".join(rel(runs_dir / r / ".done") for r in runs + rruns)
                _esles(rec, f"TE.esl.{eks}.{kisa(mod, eks)}_eksi_{rk}", f"{ad_(mod, eks)} - {ad_(refmod, eks)}", vals["test_" + km], rvals["test_" + km], src,
                       runs + rruns, f"{eks} eksen ici, test (referans: dogrulama en iyisi {ad_(refmod, eks)})", km, seeds)
            ort_t = {mod: float(np.mean(TV[(mod, eks)][1]["test_" + km])) for mod in MODELLER}
            ort_v = {mod: float(np.mean([_done(runs_dir, r)["metrics"]["valid_" + km] for r in test_ref[(mod, eks)]])) for mod in MODELLER}
            sir_t = sorted(MODELLER, key=lambda m: -ort_t[m]); sir_v = sorted(MODELLER, key=lambda m: -ort_v[m])
            tau = stats.kendalltau([ort_v[m] for m in MODELLER], [ort_t[m] for m in MODELLER])
            rec(f"TE.{eks}.{km}.siralama", f"test_siralamasi_{km}", f"{eks} ekseni", [ad_(m, eks) for m in sir_t], "",
                ";".join(rel(runs_dir / r / ".done") for m in MODELLER for r in TV[(m, eks)][0]), f"TE.*.{km}.ort buyukten kucuge",
                dogrulama_siralamasi=[ad_(m, eks) for m in sir_v], test_en_iyi=ad_(sir_t[0], eks), dogrulama_en_iyi=ad_(sir_v[0], eks),
                kendall_tau=_r6(tau.statistic), n_model=len(MODELLER), eksen=f"{eks} (K5 test)", bolum="test",
                aciklama="4 model; tau yalniz betimsel (n=4)")
    # eksen farkı: aynı model, ayarlı - varsayılan, test
    for mod in MODELLER:
        ra, va = TV[(mod, "ayarli")]; rv, vv = TV[(mod, "varsayilan")]
        src = ";".join(rel(runs_dir / r / ".done") for r in ra + rv)
        for km in ["recall@10", "ndcg@10"]:
            _esles(rec, f"TE.eksen_farki.{mod}", f"{ad_(mod, 'ayarli')} - {ad_(mod, 'varsayilan')}", va["test_" + km], vv["test_" + km], src, ra + rv,
                   "eksen farki, test (ayarli - varsayilan, ayni model)", km, seeds)
    return TV
