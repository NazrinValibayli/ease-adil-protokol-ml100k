"""Ana sonuç tablosu (tab:ana) ve EASE^R eşleştirilmiş kıyas tablosu (tab:test-ease) — evidence.json'dan üretilir.

Kullanım: PY evidence/scripts/tablo_ana.py   → evidence/tables/tablo_ana.tex, tablo_test_ease.tex
Kural: sayı yalnız evidence.json kayıtlarından; kayıt yoksa '--'.

Renk (Faz 5, hakem-yeni-tur1 B7 + k8 + k9; figure-style kural 7, kalite S8):
  tab:ana       — "sütunun en iyisi" boyaması KALDIRILDI. Referans = aynı eksen/bölümde rakip BPR (satır nötr, "ref.").
                  Bir hücre yalnız BPR'a karşı karşılaştırması ÖN-KAYITLI bir Holm ailesinde ise ve p_Holm<0.05 ise renklenir:
                  doğrulama -> birincil aile ST.aile.v2 (30 test; ST.aile.birincil), test -> TE2.ST.aile.test (2 test).
                  Aile dışı karşılaştırmalar (ör. ayarlı ItemKNN/NeuMF/LightGCN - BPR; ilk açılış testleri) renksiz kalır.
                  Renkli hücrede sütunun ikinci en yüksek ortalamasıyla eşleştirilmiş fark ham p>=0.05 ise \\ddagger (ayırt edilemez).
  tab:test-ease — p_Holm sütunu: doğrulamada v2 (30), testte 2 testlik test ailesi; aile dışı '--'.
                  Renk: aile içi p_Holm, aile dışı ham p<0.05 (bulgular.tex genel kuralı); yön = sütun tanımındaki `yon`.
"""
import json, os

KOK = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "results")
ev = json.load(open(os.path.join(KOK, "evidence.json"), encoding="utf-8"))
ev = ev["kayitlar"] if isinstance(ev, dict) and "kayitlar" in ev else ev
E = {r["id"]: r for r in ev if r.get("durum") == "gecerli"}
ALFA = 0.05
BIRINCIL = E["ST.aile.birincil"]["deger"]           # "ST.aile.v2"
AILE_V = set(E[BIRINCIL]["uyeler"])                  # doğrulama birincil aile üyeleri
AILE_T = set(E["TE2.ST.aile.test"]["uyeler"])        # test ailesi üyeleri
AILE_N = E[BIRINCIL]["deger"]
HOLM_EK = "p_holm_v2" if BIRINCIL == "ST.aile.v2" else "p_holm_ana"

MODELLER = [("ItemKNN", "itemknn"), ("BPR", "bpr"), ("NeuMF", "neumf"), ("MultiVAE", "multivae"),
            ("LightGCN", "lightgcn"), ("EASE$^{R}$", "ease")]
AD = dict((m, a) for a, m in MODELLER)
kullanilan = []


def kayit(i):
    return E.get(i)


def k(i):
    r = E[i]
    kullanilan.append(i)
    return r


def kodla(s, fark, yon="yuksek"):
    """s: '$...$' — \\iyi kalın (\\boldmath), \\kotu eğik (\\mathit); renk tek başına anlam taşımaz."""
    iyi = (fark > 0) if yon == "yuksek" else (fark < 0)
    assert s.startswith("$") and s.endswith("$")
    return f"\\iyi{{{{\\boldmath{s}}}}}" if iyi else f"\\kotu{{$\\mathit{{{s[1:-1]}}}$}}"


def idler(m):
    ta = f"TE2.{m}_ayarli" if m == "ease" else f"TE.{m}_ayarli"
    return [f"V.{m}.recall@10.ort", f"V.{m}.ndcg@10.ort", f"A.{m}_ayarli.recall@10.ort", f"A.{m}_ayarli.ndcg@10.ort",
            f"{ta}.recall@10.ort", f"{ta}.ndcg@10.ort"]


SUTUN = [("varsayilan", "recall@10", "yuksek"), ("varsayilan", "ndcg@10", "yuksek"), ("ayarli", "recall@10", "yuksek"),
         ("ayarli", "ndcg@10", "yuksek"), ("test", "recall@10", "yuksek"), ("test", "ndcg@10", "yuksek")]


def bpr_kiyasi(m, eks, met):
    """(base, aile, p_holm_id) — m'nin aynı eksen/bölümde BPR'a karşı eşleştirilmiş karşılaştırması; aile None = ön-kayıtlı ailede değil."""
    if eks == "varsayilan":
        base = f"V5.esl.{m}_eksi_bpr" if m in ("ease", "multivae") else f"EK.varsayilan.{m}_eksi_bpr"
    elif eks == "ayarli":
        base = f"A.esl.lightgcn_ayarli_eksi_bpr_ayarli" if m == "lightgcn" else f"A5.esl.{m}_ayarli_eksi_bpr_ayarli"
    else:
        base = "TE2.esl.ease_ayarli_eksi_bpr_ayarli" if m == "ease" else (f"TE.bprref.ayarli.{m}_ayarli_eksi_bpr_ayarli" if m != "multivae" else None)
    if base is None or f"{base}.{met}.fark" not in E:
        return None, None, None
    u = f"{base}.{met}"
    if eks != "test" and u in AILE_V:
        return base, "v2", f"ST.{u}.{HOLM_EK}"
    if eks == "test" and u in AILE_T:
        return base, "test", f"TE2.ST.{base[len('TE2.esl.'):]}.{met}.p_holm_test"
    return base, None, None


def ease_kiyasi(rakip, eks, met):
    """EASE^R - rakip eşleştirilmiş fark kaydı tabanı (aynı eksen/bölüm), yoksa None."""
    b = {"varsayilan": f"V5.esl.ease_eksi_{rakip}", "ayarli": f"A5.esl.ease_ayarli_eksi_{rakip}_ayarli",
         "test": f"TE2.esl.ease_ayarli_eksi_{rakip}_ayarli"}[eks]
    return b if f"{b}.{met}.p_t" in E else None


renkli, hancer, satirlar = [], [], []
ORT = {(m, c): (kayit(idler(m)[c]) or {}).get("deger") for _, m in MODELLER for c in range(6)}
for ad, m in MODELLER:
    hs, ss = [], []  # Faz 5: ortalama satırı + altında (std) satırı (kalın rakamlar tek satıra sığmıyordu; Overfull 0)
    for c, i in enumerate(idler(m)):
        r = kayit(i)
        if r is None:
            hs.append("--"); ss.append(""); continue
        kullanilan.append(i)
        s = f"${r['deger']:.4f}$"
        ss.append(f"({r['std']:.4f})")
        eks, met, yon = SUTUN[c]
        if m != "bpr":
            base, aile, ph_id = bpr_kiyasi(m, eks, met)
            if aile:
                ph = k(ph_id); pt_ = k(f"{base}.{met}.p_t"); f_ = k(f"{base}.{met}.fark")
                assert abs(ph["ham_p"] - pt_["deger"]) <= 2e-3 * max(pt_["deger"], 1e-4) + 1e-12, ph_id
                if ph["deger"] < ALFA and f_["deger"] != 0:
                    renkli.append((m, c))
                    # ikinci en yüksek ortalama (aynı sütun) ile ayırt edilebilirlik: ham p (aile dışı, keşifsel)
                    sira = sorted([x for _, x in MODELLER if ORT[(x, c)] is not None], key=lambda x: -ORT[(x, c)])
                    isr = ""
                    if sira[0] == m and len(sira) > 1:
                        eb = ease_kiyasi(sira[1], eks, met) if m == "ease" else None
                        if eb and k(f"{eb}.{met}.p_t")["deger"] >= ALFA:
                            isr = "^{\\ddagger}"; hancer.append((m, c, sira[1], eb))
                    s = kodla(s[:-1] + isr + "$", f_["deger"], yon)
        hs.append(s)
    satirlar.append(f"{ad if m != 'bpr' else 'BPR (ref.)'} & " + " & ".join(hs) + r" \\")
    satirlar.append(" & " + " & ".join(ss) + r" \\[1pt]")
satirlar[-1] = satirlar[-1][:-len("[1pt]")]
pop_r, pop_n = k("V.kir.pop.genel.tum.recall@10"), k("V.kir.pop.genel.tum.ndcg@10")
pop = (f"Pop$^{{\\ast}}$ & ${pop_r['deger']:.4f}$ & ${pop_n['deger']:.4f}$ & ${pop_r['deger']:.4f}$ & ${pop_n['deger']:.4f}$ & -- & -- \\\\\n"
       f" & ({pop_r['std']:.4f}) & ({pop_n['std']:.4f}) & ({pop_r['std']:.4f}) & ({pop_n['std']:.4f}) & & \\\\")
SUTAD = ["varsayılan doğrulama R@10", "varsayılan doğrulama NDCG@10", "ayarlı doğrulama R@10", "ayarlı doğrulama NDCG@10", "test R@10", "test NDCG@10"]
hn = ""
if hancer:
    parcalar = []
    for m, c, rk, eb in hancer:
        p_ = E[f"{eb}.{SUTUN[c][1]}.p_t"]["deger"]
        parcalar.append(f"{SUTAD[c]} ($p={p_:.3f}$)")
    hn = (f" $^{{\\ddagger}}$Sütunun en yüksek ortalaması, ama ikinci sıradaki modelden ({', '.join(sorted({AD[x[2]] for x in hancer}))}) "
          f"ayırt edilemez (eşleştirilmiş ham $p$): {'; '.join(parcalar)}.")
renk_not = (f"\\iyi{{Mavi kalın}}: rakip BPR'dan iyi; renk ``en iyi'' anlamına gelmez, yalnız ön-kayıtlı Holm ailesindeki BPR kıyaslarını "
            f"(doğrulama {AILE_N}, test 2 test) gösterir; aile dışı hücreler renksizdir.")
ana = [f"% ev: {' '.join(dict.fromkeys(kullanilan))} ST.aile.birincil {BIRINCIL} TE2.ST.aile.test",
       r"\begin{table}[!htbp]",
       r"\centering\small",
       r"\caption{Ana sonuçlar, 5 tohum: ortalama, altında std; doğrulama iki eksende, test yalnız ayarlı eksende. Renk: BPR'a (ref.) karşı Holm-düzeltilmiş $p<0.05$ (ön-kayıtlı aileler).}\label{tab:ana}",
       r"\begin{tabular*}{\textwidth}{@{\extracolsep{\fill}}lcccccc@{}}",
       r"\toprule",
       r" & \multicolumn{2}{c}{Varsayılan (doğrulama)} & \multicolumn{2}{c}{Ayarlı (doğrulama)} & \multicolumn{2}{c}{Ayarlı (test)} \\",
       r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}\cmidrule(l){6-7}",
       r"Model & R@10 & NDCG@10 & R@10 & NDCG@10 & R@10 & NDCG@10 \\",
       r"\midrule"] + satirlar + [
       r"\midrule", pop, r"\midrule",
       r"\multicolumn{7}{@{}>{\raggedright\arraybackslash}p{\dimexpr\textwidth\relax}@{}}{" + renk_not + hn +
       r" $^{\ast}$Analitik popülerlik referansı; eğitilmez. MultiVAE test kümesinde değerlendirilmedi (ön-kayıtlı kural: test yalnız doğrulamada seçilen kazanan için ikinci kez açılır). EASE$^{R}$ testi ikinci açılıştır; diğer test değerleri ilk açılıştandır. Eşleştirilmiş kıyaslar Tablo~\ref{tab:test-ease}'de.} \\",
       r"\botrule", r"\end{tabular*}", r"\end{table}", ""]

# ------------------------------------------------------------------ tab:test-ease (k8: p_Holm sütunu)
KIYAS = [("EASE$^{R}$ $-$ BPR", "ease_ayarli_eksi_bpr_ayarli"), ("EASE$^{R}$ $-$ LightGCN", "ease_ayarli_eksi_lightgcn_ayarli")]
ts, kul2 = [], []


def pf(p):
    return "$<0.001$" if p < 0.001 else f"${p:.3f}$"


def fark_hucre(on, ad_, m):
    f = kayit(f"{on}.esl.{ad_}.{m}.fark")
    p = kayit(f"{on}.esl.{ad_}.{m}.p_t")
    if f is None:
        return "-- & -- & -- & -- & --"
    kul2.extend([f["id"]] + ([p["id"]] if p else []))
    # %95 GA: ST/TE2 ga95 kaydı (doğrulama ST.<base>.ga95; test <base>.ga95) — türetilmiş değerle çapraz denetim
    gid = f"ST.{on}.esl.{ad_}.{m}.ga95" if on == "A5" else f"{on}.esl.{ad_}.{m}.ga95"
    g = kayit(gid); kul2.append(gid)
    assert f.get("std_anlami") == "sd_fark" and f["n"] == 5, f["id"]
    h = 2.7764451051977987 * f["std"] / 5 ** 0.5
    assert abs((f["deger"] - h) - g["deger"][0]) < 2e-6 and abs((f["deger"] + h) - g["deger"][1]) < 2e-6, gid
    gas = f"$[{g['deger'][0]:+.4f},\\,{g['deger'][1]:+.4f}]$"
    poz = f.get("pozitif_seed")
    pz = f"{poz}/5" if poz is not None else ""
    base = f"{on}.esl.{ad_}"
    u = f"{base}.{m}"
    if on == "A5" and u in AILE_V:
        ph = kayit(f"ST.{u}.{HOLM_EK}")
    elif on == "TE2" and u in AILE_T:
        ph = kayit(f"TE2.ST.{ad_}.{m}.p_holm_test")
    else:
        ph = None
    if ph is not None:
        kul2.append(ph["id"])
        assert abs(ph["ham_p"] - p["deger"]) <= 2e-3 * max(p["deger"], 1e-4) + 1e-12, ph["id"]
    p_renk = ph["deger"] if ph is not None else p["deger"]
    fs = f"${f['deger']:+.4f}$"
    if p_renk < ALFA and f["deger"] != 0:
        fs = kodla(fs, f["deger"], "yuksek")
    return f"{fs} & {gas} & {pf(p['deger'])} & {pf(ph['deger']) if ph is not None else '--'} & {pz}"


for ad_, kk in KIYAS:  # Faz 5: kıyas adı grup başlığı satırında (ayrı sütun değil; \small'da Overfull 0)
    ts.append(r"\multicolumn{7}{@{}l}{\textit{" + ad_ + r" (ayarlı)}} \\")
    for on, bol in (("A5", "doğrulama"), ("TE2", "test")):
        for m, mad in (("recall@10", "R@10"), ("ndcg@10", "NDCG@10")):
            ts.append(f"\\quad {bol} & {mad} & {fark_hucre(on, kk, m)} \\\\")
    ts.append(r"\addlinespace")
if ts and ts[-1] == r"\addlinespace":
    ts.pop()
test = [f"% ev: {' '.join(dict.fromkeys(kul2))} ST.aile.birincil {BIRINCIL} TE2.ST.aile.test",
        r"\begin{table}[!htbp]", r"\centering\small\setlength{\tabcolsep}{2pt}",
        r"\caption{Ayarlı EASE$^{R}$'ın ayarlı BPR ve LightGCN'e karşı eşleştirilmiş farkları, 5 tohum. Renk: aile içi $p_{\text{Holm}}$, aile dışı (--) ham $p<0.05$.}\label{tab:test-ease}",
        r"\begin{tabular*}{\textwidth}{@{\extracolsep{\fill}}llccccc@{}}", r"\toprule",
        r"Bölüm & Ölçüt & Fark & \%95 GA & $p$ & $p_{\text{Holm}}$ & $\Delta_s>0$ \\", r"\midrule"] + ts + [
        r"\midrule",
        r"\multicolumn{7}{@{}>{\raggedright\arraybackslash}p{\dimexpr\textwidth\relax}@{}}{\iyi{Mavi kalın}: EASE$^{R}$ önde. "
        + f"$p_{{\\text{{Holm}}}}$: doğrulamada ön-kayıtlı {AILE_N} testlik birincil aile, testte ön-kayıtlı 2 testlik test ailesi (R@10, NDCG@10); "
        + r"--: Holm ailesi dışı (keşifsel). $\Delta_s>0$: farkın pozitif olduğu tohum sayısı.} \\",
        r"\botrule", r"\end{tabular*}", r"\end{table}", ""]

for ad, satir in (("tablo_ana.tex", ana), ("tablo_test_ease.tex", test)):
    with open(os.path.join(KOK, "tables", ad), "w", encoding="utf-8") as f:
        f.write("\n".join(satir))
    print("yazildi", ad)
eksik = [i for _, m in MODELLER for i in idler(m) if i not in E]
print("eksik kayit:", eksik)
print("tab:ana renkli:", [(AD[m], SUTAD[c]) for m, c in renkli], "| hancer:", [(AD[m], SUTAD[c], AD[r]) for m, c, r, _ in hancer])
