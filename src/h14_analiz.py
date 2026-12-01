"""H14 kapasite karti tahlili (yalniz VALIDATION; test metriklerine bakmaz).
Kural (hipotezler/H14.md, on-kayitli): her kol a icin Delta_kap = a - ebeveyn, Delta_E = ease-ayarli - a (eslestirilmis n=5,
iki yonlu t, ham p). "dayanikli" <=> DORT kolda Delta_E >= +0.008 VE p_E < .05 VE tavanlar asilmadi; aksi halde "kapasiteyle kapanabilir".
Ebeveynler ve hedef cizgisi kartta adi gecen ozgun kosumlardir; tur6 referans tekrarlari yalniz mekanik denetimdir (+-0.001).
Kullanim (WS kokunden): PY -I -X utf8 scripts/h14_analiz.py  -> sonuclar/h14-kapasite.json
"""
import json
from pathlib import Path
import numpy as np
from scipy import stats

WS = Path(__file__).resolve().parent.parent
RUNS = WS / "runs"
SEEDS = [2020, 2021, 2022, 2023, 2024]
ESIK = 0.008
OZGUN = {  # kartta adi gecen ebeveyn / hedef kosumlari
    "bpr-ayarli": ["20261010-100413", "20261010-101534", "20261010-102709", "20261010-103525", "20261010-104421"],
    "lightgcn-ayarli": ["20261011-131924", "20261011-133509", "20261011-134719", "20261011-135912", "20261011-141224"],
    "ease-ayarli": ["20261012-143509", "20261012-143730", "20261012-143946", "20261012-144133", "20261012-144343"],
}
KOLLAR = {"bpr-ayarli-d128": ("bpr-ayarli", 128), "bpr-ayarli-d256": ("bpr-ayarli", 256),
          "lightgcn-ayarli-d128": ("lightgcn-ayarli", 128), "lightgcn-ayarli-d256": ("lightgcn-ayarli", 256)}
METRIKLER = ["valid_recall@10", "valid_ndcg@10", "valid_mrr@10", "valid_hit@10"]
TUR6_KESIM = "20261014-2200"


def done(d):
    return json.loads((d / ".done").read_text(encoding="utf-8"))


def ozgun(var):
    out = []
    for s, ts in zip(SEEDS, OZGUN[var]):
        d = RUNS / f"{ts}_{var}_s{s}"; dn = done(d); assert dn["rc"] == 0 and int(dn["metrics"]["seed"]) == s, d
        out.append((d.name, dn["metrics"]))
    return out


def tur6(var):
    out = []
    for s in SEEDS:
        c = sorted(d for d in RUNS.iterdir() if d.is_dir() and d.name.endswith(f"_{var}_s{s}") and d.name[:13] >= TUR6_KESIM
                   and (d / ".done").exists())
        if not c:
            return None
        dn = done(c[-1])
        if dn["rc"] != 0 or not dn.get("metrics_var"):
            return None
        out.append((c[-1].name, dn["metrics"]))
    return out


def eslesik(a, b):  # a - b
    a, b = np.array(a), np.array(b); d = a - b
    p = float(stats.ttest_rel(a, b).pvalue) if d.std(ddof=1) > 0 else (0.0 if d.mean() != 0 else 1.0)
    ga = 2.7764451051977987 * d.std(ddof=1) / np.sqrt(len(d))
    # TOST +-ESIK
    se = d.std(ddof=1) / np.sqrt(len(d))
    p_tost = float(max(stats.t.sf((d.mean() + ESIK) / se, len(d) - 1), stats.t.sf((ESIK - d.mean()) / se, len(d) - 1))) if se > 0 else 0.0
    return {"fark": float(d.mean()), "sd": float(d.std(ddof=1)), "ga95": [float(d.mean() - ga), float(d.mean() + ga)],
            "p_t": p, "p_tost_0008": p_tost, "seed_fark": [float(x) for x in d], "yon_pozitif": int((d > 0).sum())}


def holm(ps):
    idx = sorted(range(len(ps)), key=lambda i: ps[i]); m = len(ps); out = [0.0] * m; run = 0.0
    for r, i in enumerate(idx):
        run = max(run, min(1.0, (m - r) * ps[i])); out[i] = run
    return out


ref = {v: ozgun(v) for v in OZGUN}
sonuc = {"kart": "H14", "split": "validation", "esik": ESIK, "ebeveyn_kosumlari": {v: [n for n, _ in r] for v, r in ref.items()},
         "mekanik": {}, "kollar": {}, "eksik": []}

# mekanik denetim: tur6 referans tekrarlari ozgun ortalamanin +-0.001 icinde
for v in ("bpr-ayarli", "ease-ayarli"):
    t = tur6(v)
    if t is None:
        sonuc["eksik"].append(v); continue
    o = np.mean([m["valid_recall@10"] for _, m in ref[v]]); n = np.mean([m["valid_recall@10"] for _, m in t])
    sonuc["mekanik"][v] = {"ozgun_ort": float(o), "tur6_ort": float(n), "fark": float(n - o), "ihlal": int(abs(n - o) > 0.001),
                            "kosumlar": [k for k, _ in t]}

ease = [m for _, m in ref["ease-ayarli"]]
for kol, (eb, d) in KOLLAR.items():
    t = tur6(kol)
    if t is None:
        sonuc["eksik"].append(kol); continue
    km = [m for _, m in t]; em = [m for _, m in ref[eb]]
    for m in km:
        assert m["n_param"] == 2627 * d, (kol, m["n_param"])
        assert m["split_eslesti"] == 1 and m["kopru_tutarli"] == 1, kol
    r = {"ebeveyn": eb, "d": d, "n_param": km[0]["n_param"], "kosumlar": [k for k, _ in t],
         "best_epoch": [m["best_epoch"] for m in km], "epoch_sayisi": [m["epoch_sayisi"] for m in km],
         "epoch_tren_ort_sn": float(np.mean([m["epoch_tren_ort_sn"] for m in km])),
         "sure_sn_ort": float(np.mean([m["toplam_sure_sn"] for m in km])),
         "tavan_bayragi": int(sum(m["best_epoch"] >= 275 for m in km) >= 3)}
    for met in METRIKLER:
        kv = [m[met] for m in km]
        r[met] = {"ort": float(np.mean(kv)), "std": float(np.std(kv, ddof=1)), "seed": kv,
                  "kap": eslesik(kv, [m[met] for m in em]), "E": eslesik([m[met] for m in ease], kv)}
    R = r["valid_recall@10"]; dk, de = R["kap"], R["E"]
    tavan = dk["fark"] > 0.030 or R["ort"] > 0.28
    r["kirmizi_bayrak"] = int(tavan)
    if de["fark"] >= ESIK and de["p_t"] < .05:
        e = "E1"
    elif 0 < de["fark"] < ESIK and de["p_t"] < .05:
        e = "E2"
    elif de["p_tost_0008"] < .05 or de["fark"] <= 0:
        e = "E3"
    else:
        e = "E4"
    if dk["fark"] >= ESIK and dk["p_t"] < .05:
        k = "K+"
    elif dk["fark"] <= -ESIK and dk["p_t"] < .05:
        k = "K-"
    elif abs(dk["fark"]) < ESIK:
        k = "K0"
    else:
        k = "ayirt-edilemez"
    r["E_etiket"], r["K_etiket"] = e, k
    r["dayanikli"] = int(e == "E1" and not tavan)
    sonuc["kollar"][kol] = r

if not sonuc["eksik"]:
    ks = list(KOLLAR)
    ps = [sonuc["kollar"][k]["valid_recall@10"]["kap"]["p_t"] for k in ks] + [sonuc["kollar"][k]["valid_recall@10"]["E"]["p_t"] for k in ks]
    h = holm(ps)
    for i, k in enumerate(ks):
        sonuc["kollar"][k]["valid_recall@10"]["kap"]["p_holm8"] = h[i]
        sonuc["kollar"][k]["valid_recall@10"]["E"]["p_holm8"] = h[i + 4]
    sonuc["genel_karar"] = "dayanikli" if all(sonuc["kollar"][k]["dayanikli"] for k in ks) else "kapasiteyle kapanabilir"
    sonuc["mekanik_ihlal"] = int(any(v["ihlal"] for v in sonuc["mekanik"].values()))
    b128, b256 = sonuc["kollar"]["bpr-ayarli-d128"], sonuc["kollar"]["bpr-ayarli-d256"]
    sonuc["bpr_d512_kosulu"] = int(b256["valid_recall@10"]["kap"]["fark"] >= 0.004 and b256["valid_recall@10"]["ort"] > b128["valid_recall@10"]["ort"])

(WS / "results").mkdir(exist_ok=True)
(WS / "results" / "h14-kapasite.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")
print("eksik:", sonuc["eksik"])
for k, r in sonuc["kollar"].items():
    R = r["valid_recall@10"]
    print(f"{k:22s} R@10 {R['ort']:.4f}±{R['std']:.4f}  Dkap {R['kap']['fark']:+.4f} p={R['kap']['p_t']:.3f}  "
          f"DE {R['E']['fark']:+.4f} p={R['E']['p_t']:.4f}  {r['E_etiket']} {r['K_etiket']}  best_ep {r['best_epoch']}")
print("mekanik:", {k: (round(v["fark"], 5), v["ihlal"]) for k, v in sonuc["mekanik"].items()})
print("genel:", sonuc.get("genel_karar"), " d512 kosulu:", sonuc.get("bpr_d512_kosulu"))
