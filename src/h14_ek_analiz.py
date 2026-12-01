"""H14 ek tahlil (son hakem turu; yalnız VALIDATION, eğitim yok):
 (a) ön-kayıtlı ikincil kırılım: d=256 kolu − kendi d=64 ebeveyni (sonuclar/h14-kirilim-seed.csv, hata_analizi.py çıktısı)
 (b) yuvarlanmamış Δ_E: per_user_valid.csv (6 ondalık) kullanıcı ortalamasından; RecBole metric_decimal_place=4
 (c) kuyruk süreleri: tur6-kapasite (10 tamam satır, .done sure_sn toplamı; durdurulan satır hariç) + tur6-kapasite-devam (KUYRUK.done)
 (d) medyan best_epoch: ebeveynler (özgün koşumlar) ve kollar
 (e) kartın ön-kayıtlı beklenen aralıkları (H14.md, 'Beklenen etki' satırı) ve Δ_kap'ın aralık içinde olup olmadığı
Kullanım (WS kökünden): PY -I -X utf8 scripts/h14_ek_analiz.py -> sonuclar/h14-ek.json
"""
import json, re
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats

WS = Path(__file__).resolve().parent.parent
RUNS = WS / "runs"
S = json.loads((WS / "results" / "h14-kapasite.json").read_text(encoding="utf-8"))
out = {}

# (a)
K = pd.read_csv(WS / "results" / "h14-kirilim-seed.csv")
OLC = [("populerlik", "oneri", "coverage@10"), ("populerlik", "oneri", "head20_payi"), ("isabet_oge", "kuyruk80", "valid_isabet_orani"),
       ("isabet_oge_bant", "P2", "valid_isabet_orani"), ("isabet_oge", "head20", "valid_isabet_orani")]
kir = {}
for kol, eb in [("bpr-ayarli-d256", "bpr-ayarli"), ("lightgcn-ayarli-d256", "lightgcn-ayarli")]:
    kir[kol] = {}
    for b, g, m in OLC:
        sel = K[(K.bolum == b) & (K.grup == g) & (K.metrik == m)]
        a = sel[sel.model == kol].set_index("seed").deger.sort_index(); e = sel[sel.model == eb].set_index("seed").deger.sort_index()
        assert list(a.index) == list(e.index) == [2020, 2021, 2022, 2023, 2024], (kol, m)
        d = (a - e).values
        kir[kol][f"{b}.{g}.{m}"] = {"kol_ort": float(a.mean()), "ebeveyn_ort": float(e.mean()), "fark": float(d.mean()),
                                    "p_t": float(stats.ttest_rel(a.values, e.values).pvalue), "yon_pozitif": int((d > 0).sum())}
out["kirilim_d256"] = kir
# kırılımın kullandığı ebeveyn koşumlarının özgün koşumlarla aynı ölçütü verdiği (en yeni = tur6 tekrarı bpr için)
gen = K[(K.bolum == "genel") & (K.grup == "tum") & (K.metrik == "recall@10")]
for v in ("bpr-ayarli", "lightgcn-ayarli", "bpr-ayarli-d256", "lightgcn-ayarli-d256"):
    m = gen[gen.model == v].set_index("seed").deger.sort_index().values
    ref = S["kollar"][v]["valid_recall@10"]["seed"] if v in S["kollar"] else None
    if ref is None:
        ref = [json.loads((RUNS / r / ".done").read_text(encoding="utf-8"))["metrics"]["valid_recall@10"] for r in S["ebeveyn_kosumlari"][v]]
    assert np.allclose(np.round(m, 4), ref, atol=1e-4), (v, m, ref)


# (b)
def pu(run):
    return pd.read_csv(RUNS / run / "per_user_valid.csv")["recall@10"].mean()


ease_runs = S["ebeveyn_kosumlari"]["ease-ayarli"]
yuv = {}
for kol, r in S["kollar"].items():
    e = np.array([pu(x) for x in ease_runs]); a = np.array([pu(x) for x in r["kosumlar"]])
    assert np.allclose(np.round(a, 4), r["valid_recall@10"]["seed"], atol=1.01e-4), kol
    yuv[kol] = {"fark_yuvarlanmamis": float((e - a).mean()), "fark_kayitli": r["valid_recall@10"]["E"]["fark"],
                "p_t": float(stats.ttest_rel(e, a).pvalue), "esik_ustu": int((e - a).mean() >= 0.008)}
cfg = (RUNS / ease_runs[0] / "recbole_config.txt").read_text(encoding="utf-8", errors="replace")
out["yuvarlanmamis_delta_E"] = yuv
out["metric_decimal_place"] = int(re.search(r"metric_decimal_place\S*\s*=\S*\s*(\d+)", re.sub(r"\x1b\[[0-9;]*m", "", cfg)).group(1))

# (c)
ilk = sorted(d for d in RUNS.iterdir() if d.is_dir() and "20261014-2229" <= d.name[:15] <= "20261014-2330")
tam = [d for d in ilk if (d / ".done").exists() and json.loads((d / ".done").read_text(encoding="utf-8"))["rc"] == 0]
yarim = [d.name for d in ilk if d not in tam]
s1 = sum(json.loads((d / ".done").read_text(encoding="utf-8"))["sure_sn"] for d in tam)
kd = json.loads((RUNS / "kuyruklar" / "tur6-kapasite-devam.KUYRUK.done").read_text(encoding="utf-8"))
assert len(tam) == 10 and kd["basarili"] == kd["toplam"] == 24
out["kuyruk"] = {"tur6-kapasite": {"tamam_satir": len(tam), "sure_sn": round(s1, 1), "durdurulan": yarim},
                 "tur6-kapasite-devam": {"satir": 24, "sure_sn": kd["sure_sn"]},
                 "toplam_koşum_saat": round((s1 + kd["sure_sn"]) / 3600, 2)}

# (d)
def be(runs):
    return [json.loads((RUNS / r / ".done").read_text(encoding="utf-8"))["metrics"]["best_epoch"] for r in runs]


out["best_epoch_medyan"] = {v: float(np.median(be(S["ebeveyn_kosumlari"][v]))) for v in ("bpr-ayarli", "lightgcn-ayarli")}
out["best_epoch_medyan"].update({k: float(np.median(r["best_epoch"])) for k, r in S["kollar"].items()})

# (e)
md = (WS / "preregistration" / "hypotheses" / "H14.md").read_text(encoding="utf-8")
sat = next(l for l in md.splitlines() if l.startswith("| Beklenen etki"))
bek = {}
for kol, ad in [("bpr-ayarli-d128", "bpr-d128"), ("bpr-ayarli-d256", "bpr-d256"), ("lightgcn-ayarli-d128", "lightgcn-d128"), ("lightgcn-ayarli-d256", "lightgcn-d256")]:
    m = re.search(re.escape(ad) + r" \*\*\[([−\-+0-9.]+), ([−\-+0-9.]+)\]", sat)
    lo, hi = (float(x.replace("−", "-")) for x in m.groups())
    f = S["kollar"][kol]["valid_recall@10"]["kap"]["fark"]
    bek[kol] = {"aralik": [lo, hi], "olculen": f, "icinde": int(lo <= f <= hi)}
out["beklenti_kap"] = bek

(WS / "results" / "h14-ek.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({k: out[k] for k in ("yuvarlanmamis_delta_E", "kuyruk", "best_epoch_medyan", "beklenti_kap", "metric_decimal_place")}, ensure_ascii=False, indent=1))
for kol, d in kir.items():
    for k, v in d.items():
        print(kol, k, f"{v['ebeveyn_ort']:.4f}->{v['kol_ort']:.4f} fark {v['fark']:+.4f} p={v['p_t']:.3f} poz {v['yon_pozitif']}/5")
