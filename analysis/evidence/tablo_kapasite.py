"""tab:kapasite — H14 kapasite denetimi (yalnız doğrulama): kol başına n_param, R@10 ort±std, Δ_kap (kol − d=64 ebeveyn), Δ_E (EASE^R − kol).
Bütün sayılar evidence.json'dan (H14.*, C.kapasite.*, A.*); GA = fark ± t_{0.975,4}·sd/√5 kayıttaki ga95 alanı.
Kullanım: PY evidence/scripts/tablo_kapasite.py  -> evidence/tables/tablo_kapasite.tex
"""
import json
from pathlib import Path

MWS = Path(__file__).resolve().parents[2]
ev = {k["id"]: k for k in json.loads((MWS / "results" / "evidence.json").read_text(encoding="utf-8"))["kayitlar"]}
KUL = []


def g(i):
    KUL.append(i); return ev[i]


def p(x):
    return "$<0.001$" if x < 0.001 else f"${x:.3f}$"


def fE(x):  # eşiğe 0.0005'ten yakın marj beş haneyle (yuvarlama eşiğin üstünde/altında yanıltmasın)
    return f"{x:+.4f}" + ("^{\\dagger}" if abs(x - 0.008) < 0.0001 else "")  # eşiğe 0.0001'den yakın marj: dipnotta beş hane


def ga(a):
    return f"$[{a[0]:+.4f},\\,{a[1]:+.4f}]$"


SATIR = []
for m, ad, eb_ort, eb_np in [("bpr", "BPR", "A.bpr_ayarli.recall@10.ort", "C.bpr.n_param"),
                             ("lightgcn", "LightGCN", "A.lightgcn_ayarli.recall@10.ort", "C.lightgcn.n_param")]:
    e = g(eb_ort)
    SATIR.append(f"{ad} & 64 & ${g(eb_np)['deger']:,}$ & ${e['deger']:.4f}\\pm{e['std']:.4f}$ & -- & -- & -- & -- \\\\".replace(",", "\\,"))
    for d in (128, 256):
        kol = f"{m}-ayarli-d{d}"
        o = g(f"H14.{kol}.recall@10.ort")
        k = g(f"H14.esl.{kol}_eksi_{m}-ayarli.recall@10.fark")
        E = g(f"H14.esl.ease_ayarli_eksi_{kol}.recall@10.fark")
        n = g(f"C.kapasite.{kol}.n_param")["deger"]
        SATIR.append(f"{ad} & {d} & ${n:,}$".replace(",", "\\,") +
                     f" & ${o['deger']:.4f}\\pm{o['std']:.4f}$ & ${k['deger']:+.4f}$ & {p(k['p_t'])} & \\iyi{{{{\\boldmath${fE(E['deger'])}$}}}} & {ga(E['ga95'])}, {p(E['p_t'])}, {E['yon_pozitif']}/5 \\\\")
    SATIR.append("\\addlinespace")
SATIR.pop()
ea = g("A.ease_ayarli.recall@10.ort"); en = g("C.kapasite.ease.serbest_agirlik")["deger"]
g("H14.genel_karar")
govde = "\n".join(SATIR)
tex = f"""% ev: {' '.join(dict.fromkeys(KUL))}
\\begin{{table}}[!htbp]
\\centering\\small\\setlength{{\\tabcolsep}}{{2pt}}
\\caption{{Kapasite denetimi (H14; yalnız doğrulama, 5 tohum): ayarlı BPR ve LightGCN'de yalnız gömme boyutu $d$ değişir. $\\Delta_{{\\text{{kap}}}}$: kol $-$ $d=64$ kolu; $\\Delta_E$: ayarlı EASE$^{{R}}$ $-$ kol.}}\\label{{tab:kapasite}}
\\begin{{tabular*}}{{\\textwidth}}{{@{{\\extracolsep{{\\fill}}}}lcccccc>{{\\raggedright\\arraybackslash}}p{{0.22\\textwidth}}@{{}}}}
\\toprule
Model & $d$ & Param. & R@10 & $\\Delta_{{\\text{{kap}}}}$ & $p_{{\\text{{kap}}}}$ & $\\Delta_E$ & $\\Delta_E$: \\%95 GA, $p$, $\\Delta_s>0$ \\\\
\\midrule
{govde}
\\midrule
\\multicolumn{{8}}{{@{{}}>{{\\raggedright\\arraybackslash}}p{{\\dimexpr\\textwidth\\relax}}@{{}}}}{{\\iyi{{Mavi kalın}}: ön-kayıtlı kural sağlandı ($\\Delta_E\\ge+0.008$, ham $p<0.05$); dört kolda da sağlandığı için kartın kararı ``kapasiteye dayanıklı''dır ($d\\le256$). $^{{\\dagger}}$Beş haneyle ${g('H14.esl.ease_ayarli_eksi_bpr-ayarli-d128.recall@10.fark')['deger']:+.5f}$, kullanıcı başına yuvarlanmamış ölçütlerden ${g('H14.esl.ease_ayarli_eksi_bpr-ayarli-d128.recall@10.fark_yuvarlanmamis')['deger']:+.5f}$. $p$: iki yönlü eşleştirilmiş $t$, ham. Seçilen hiperparametreler $d=64$'ten taşınır; ayarlı EASE$^{{R}}$: $0.2419\\pm0.0073$. Kapasite ailesi Holm (8 test): $\\Delta_E$ için $p_{{\\text{{Holm}}}}\\le0.037$, $\\Delta_{{\\text{{kap}}}}$ için $\\ge0.519$. Kart iki test açılışından sonra, bir iç değerlendirme turunun önerisiyle yazılmıştır; test açılmamıştır.}} \\\\
\\botrule
\\end{{tabular*}}
\\end{{table}}
""".replace(f"{en:,}", f"${en:,}$".replace(",", "\\,"))
_K = ["bpr-ayarli-d128", "bpr-ayarli-d256", "lightgcn-ayarli-d128", "lightgcn-ayarli-d256"]
assert round(max(ev[f"H14.esl.ease_ayarli_eksi_{k}.recall@10.fark"]["p_holm_kapasite8"] for k in _K), 3) == 0.037  # dipnot metni
assert round(min(ev[f"H14.esl.{k}_eksi_{k.split('-')[0]}-ayarli.recall@10.fark"]["p_holm_kapasite8"] for k in _K), 3) == 0.519
assert abs(ea["deger"] - 0.2419) < 5e-5 and abs(ea["std"] - 0.0073) < 5e-5
(MWS / "results" / "tables" / "tablo_kapasite.tex").write_text(tex, encoding="utf-8")
print(tex)
