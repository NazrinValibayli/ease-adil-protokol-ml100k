# -*- coding: utf-8 -*-
"""Makale tabloları üreticisi — hücreler YALNIZ evidence/evidence.json kayıtlarından gelir.

Kurallar: figure-style.md §A4 (tek sütunlu Springer -> `table` + `tabular*{\\textwidth}`/`tabularx{\\textwidth}`,
\\small, caption üstte, booktabs, \\botrule), kural 7 + kalite-kurallari S8 (metrik yönü sütun tanımında `yon`;
\\iyi/\\kotu kodla, yalnız anlamlı farklar (p<0.05) renklenir, referans satırı nötr).
Çalıştırma: python -I -X utf8 evidence/scripts/build_tables.py
Çıktı: evidence/tables/tablo1_veri.tex, tablo2_replikasyon.tex, tablo3_varsayilan.tex (eski, tab:varsayilan), tablo3_eksenler.tex (NİHAİ, tab:eksenler),
tablo4_secim_metrigi.tex, tablo5_sabir.tex (zincir, tab:sabir), tablo6_test.tex (tab:test; YALNIZ K5 test 8x5 tamamsa)
"""
import json
import os
from pathlib import Path

MWS = Path(__file__).resolve().parents[2]
# KANIT_JSON / TABLO_OUT yalnız sahte-veri sınaması içindir (gerçek defter ve tablolar varsayılan yollarda)
EV = {k["id"]: k for k in json.loads(Path(os.environ.get("KANIT_JSON", MWS / "results" / "evidence.json")).read_text(encoding="utf-8"))["kayitlar"]}
OUT = Path(os.environ.get("TABLO_OUT", MWS / "results" / "tables")); OUT.mkdir(parents=True, exist_ok=True)
ALFA = 0.05
KULLANILAN = {}


def e(id):
    k = EV[id]
    assert k["durum"] == "gecerli", f"terk/gecersiz kayit tabloya giremez: {id}"
    KULLANILAN.setdefault(CUR[0], []).append(id)
    return k


def f4(x, n=4):
    return f"{x:.{n}f}"


def binlik(x):
    s = f"{int(x):,}".replace(",", "\\,")
    return s


def pm(id, n=4):
    k = e(id)
    return f"${f4(k['deger'], n)} \\pm {f4(k['std'], n)}$"


def kodla(metin, fark, p, yon):
    """yon: 'yuksek' (büyük iyi) | 'dusuk' (küçük iyi). Yalnız p<ALFA iken renklenir; aksi nötr."""
    if p is None or p >= ALFA or fark == 0:
        return metin
    iyi = (fark > 0) if yon == "yuksek" else (fark < 0)
    # matematik kipindeki sayılara \textbf/\textit işlemez -> yedek kodlama (kalın/eğik) kaybolur (figure-style kural 7).
    # Düzeltme (2026-10-11): kalın için \boldmath, eğik için \mathit math içinde uygulanır.
    if metin.startswith("$") and metin.endswith("$") and len(metin) > 2:
        metin = f"{{\\boldmath{metin}}}" if iyi else f"$\\mathit{{{metin[1:-1]}}}$"
    return f"\\iyi{{{metin}}}" if iyi else f"\\kotu{{{metin}}}"


def pfmt(p):
    return f"{p:.3f}" if p >= 0.001 else "<0.001"


# ------------------------------------------------------------------ Holm renk kuralı (hakem tur 2, N1 — 2026-10-12)
# Bulgular'daki kuralla birebir (şef, 2026-10-12): birincil Holm ailesinin (ST.aile.ana) üyeleri p_Holm < ALFA ile,
# aile dışı (keşifsel: test bölümü, MRR@10 sütunu, hp adımı/ayrıştırma) hücreler ham p < ALFA ile renklenir.
# Aile üyesi + ham p < ALFA ama p_Holm >= ALFA -> nötr, p yanında \ddagger (tablo altı notta açıklanır).
# Faz 5 (2026-10-14, hakem-yeni-tur1 Ö1): TEK ön-kayıtlı birincil aile = ST.aile.v2 (30 test; H11.md; kayıt ST.aile.birincil).
# 22'lik ST.aile.ana ikincil (ilk dört turun ailesi) olarak defterde kalır; renk ve p_Holm hücreleri v2'den gelir.
BIRINCIL = EV["ST.aile.birincil"]["deger"] if "ST.aile.birincil" in EV else "ST.aile.ana"
HOLM_EK = "p_holm_v2" if BIRINCIL == "ST.aile.v2" else "p_holm_ana"
AILE = set(EV[BIRINCIL]["uyeler"]) if BIRINCIL in EV else set()
AILE_N = EV[BIRINCIL]["deger"] if BIRINCIL in EV else 0
IS_HOLM = "\\ddagger"
DURUM = {}  # tablo başına sıfırlanır (tablo_bas)


def tablo_bas():
    DURUM.update(renkli=0, isaret=set(), aile=0, disi=0)


tablo_bas()


def renk(metin, fark, p_id, yon):
    """p_id: '<karşılaştırma>.p_t' kaydı. Döner: (metin, isaret) — isaret '' | IS_HOLM."""
    ham = e(p_id)["deger"]
    if ham is None:
        return metin, ""
    base = p_id[:-len(".p_t")] if p_id.endswith(".p_t") else None
    if base in AILE:
        DURUM["aile"] += 1
        ph = e(f"ST.{base}.{HOLM_EK}")
        assert abs(ph["ham_p"] - ham) <= 2e-3 * max(ham, 1e-4) + 1e-12, (p_id, ph["ham_p"], ham)
        if ph["deger"] < ALFA and fark != 0:
            DURUM["renkli"] += 1
            return kodla(metin, fark, ph["deger"], yon), ""
        if ham < ALFA:
            DURUM["isaret"].add(IS_HOLM)
            return metin, IS_HOLM
        return metin, ""
    DURUM["disi"] += 1
    if ham < ALFA and fark != 0:
        DURUM["renkli"] += 1
    return kodla(metin, fark, ham, yon), ""


def isaretle(pmetin, isaret):
    """'$p=0.005$' -> '$p=0.005^{\\ddagger}$' (isaret boşsa değişmez)."""
    if not isaret:
        return pmetin
    assert pmetin.endswith("$"), pmetin
    return pmetin[:-1] + "^{" + isaret + "}$"


AILE_REF = "(Bölüm~\\ref{sec:yontem-istatistik})"  # aile boyutu caption bütçesi (≤25) nedeniyle not satırında (AILE_NOT)
AILE_NOT = f"$p_{{\\text{{Holm}}}}$: ön-kayıtlı {AILE_N} testlik birincil aile."
LEJANT = "\\iyi{Mavi kalın}/\\kotu{kırmızı eğik}"


def renk_cumlesi(lejant=None, yon_metni="iyi/kötü"):
    """Caption'daki tek cümlelik renk kuralı; tablodaki karşılaştırma türlerine (aile içi/dışı) göre.
    lejant verilmezse renk anahtarı tablo altı nota (not_satiri(lejant=...)) yazılır — caption bütçesi ≤25 kelime."""
    if DURUM["aile"] and DURUM["disi"]:
        return f"Renk: aile içi Holm-düzeltilmiş, aile dışı ham $p<0.05$ {AILE_REF}."
    if DURUM["disi"]:
        return "Renk: ham $p<0.05$ (Holm ailesi dışı, keşifsel)."
    if DURUM["renkli"] and lejant:
        return f"{lejant}: Holm-düzeltilmiş $p<0.05$ ile {yon_metni} {AILE_REF}."
    if DURUM["renkli"]:
        return f"Renk: Holm-düzeltilmiş $p<0.05$ {AILE_REF}."
    return f"Renk: Holm-düzeltilmiş $p<0.05$; burada yok {AILE_REF}."


def not_satiri(nsutun, ek=(), lejant=None):
    """Tablo altı not satırı: renk anahtarı (tabloda renkli hücre varsa) + kullanılan işaretler (+ ek açıklamalar)."""
    parca = list(ek)
    if DURUM["aile"]:  # Faz 5: birincil aile v2 (30) adı not satırında
        parca.append(AILE_NOT)
    if lejant and DURUM["renkli"]:
        parca.append(lejant + ".")
    if IS_HOLM in DURUM["isaret"]:
        parca.append("$^{\\ddagger}$Ham $p<0.05$, Holm sonrası $\\ge 0.05$; renklenmez.")
    if not parca:
        return []
    return [BS + "midrule",
            BS + "multicolumn{" + str(nsutun) + "}{@{}>{" + BS + "raggedright" + BS + "arraybackslash}p{" + BS + "dimexpr" + BS + "textwidth" + BS + "relax}@{}}{"
            + " ".join(parca) + "} " + BS + BS]

def yaz(ad, govde):
    (OUT / ad).write_text(govde, encoding="utf-8")


CUR = [""]
BS = "\\"  # tek ters bölü
# ------------------------------------------------------------------ Tablo 1: veri / split
CUR[0] = "tablo1_veri.tex"
satirlar = []
satirlar.append(["Tüm veri", binlik(e("D.etkilesim_sayisi")["deger"]), "1.0000", str(e("D.kullanici_sayisi")["deger"]), str(e("D.oge_sayisi")["deger"]), "--", "--"])
for bol, ad, sz in [("train", "Eğitim", None), ("valid", "Doğrulama", "D.sizinti2020.valid_vs_train.oran_once"), ("test", "Test", "D.sizinti2020.test_vs_train.oran_once")]:
    satirlar.append([ad, binlik(e(f"D.split2020.{bol}.etkilesim")["deger"]), f4(e(f"D.split2020.{bol}.oran")["deger"]),
                     str(e(f"D.split2020.{bol}.kullanici")["deger"]), str(e(f"D.split2020.{bol}.oge")["deger"]),
                     str(e(f"D.split2020.{bol}.soguk_oge_etk")["deger"]) if bol != "train" else "--",
                     f"{100 * e(sz)['deger']:.2f}" if sz else "--"])
govde = "\n".join(" & ".join(r) + " \\\\" for r in satirlar)
yaz("tablo1_veri.tex", f"""% ev: D.etkilesim_sayisi D.kullanici_sayisi D.oge_sayisi D.split2020.* D.sizinti2020.*_vs_train.oran_once
\\begin{{table}}[!htbp]
\\centering\\small
\\caption{{ML-100K bölme istatistikleri (RS 8:1:1, RO, kullanıcıya göre gruplu, tohum 2020). Sızıntı: kullanıcının son eğitim etkileşiminden önce kalan hedef etkileşimlerinin payı.}}\\label{{tab:veri}}
\\begin{{tabular*}}{{\\textwidth}}{{@{{\\extracolsep{{\\fill}}}}lcccccc}}
\\toprule
Bölüm & Etkileşim & Pay & Kullanıcı & Öğe & Soğuk öğe etk. & Sızıntı [\\%] \\\\
\\midrule
{govde}
\\botrule
\\end{{tabular*}}
\\end{{table}}
""")

# ------------------------------------------------------------------ Tablo 2: replikasyon
CUR[0] = "tablo2_replikasyon.tex"
METR = [("recall@10", "Recall@10"), ("ndcg@10", "NDCG@10"), ("mrr@10", "MRR@10"), ("hit@10", "Hit@10")]
rows = []
for ad, key, atif in [("RecBole belge günlüğü", "quickstart", "recbole_2025_quickstart"), ("RecBole README günlüğü", "readme", "recbole_2025_v121")]:
    assert e(f"L.bpr.{key}.valid_recall@10")["kaynak"] == "literatur" and e(f"L.bpr.{key}.valid_recall@10")["atif"] == atif
    rows.append([f"{ad}~\\cite{{{atif}}}$^{{\\dagger}}$", "1"] + [f4(e(f"L.bpr.{key}.valid_{m}")["deger"]) for m, _ in METR]
                + [str(e(f"L.bpr.{key}.best_epoch")["deger"])])
rows.append(["Kabul aralığı ($\\pm$0.015)$^{\\dagger}$", "--",
             f"[{f4(e('L.replikasyon.kabul_alt')['deger'])}, {f4(e('L.replikasyon.kabul_ust')['deger'])}]", "--", "--", "--", "--"])
mid = len(rows)
s0 = "R.bprqs.{m}.s2020"
rows.append(["Hızlı başlangıç \\texttt{test.yaml}, tohum 2020", "1"] + [f4(e(f"R.bprqs.{m}.s2020")["deger"]) for m, _ in METR]
            + [str(e("R.bprqs.best_epoch.s2020")["deger"])])
import statistics as st


def be_pm(onek):
    v = [e(f"{onek}.best_epoch.s{s}")["deger"] for s in [2020, 2021, 2022, 2023, 2024]]
    return f"${st.mean(v):.1f} \\pm {st.stdev(v):.1f}$"


for onek, ad in [("R.bprqs", "Hızlı başlangıç \\texttt{test.yaml}"), ("R.bpr", "RecBole varsayılanı")]:
    v = [e(f"{onek}.best_epoch.s{s}")["deger"] for s in [2020, 2021, 2022, 2023, 2024]]
    rows.append([f"{ad}, ortalama", "5"] + [f4(e(f"{onek}.{m}.ort")["deger"]) for m, _ in METR] + [f"{st.mean(v):.1f}"])
    rows.append(["\\quad standart sapma", ""] + [f"({f4(e(f'{onek}.{m}.ort')['std'])})" for m, _ in METR] + [f"({st.stdev(v):.1f})"])
lines = [" & ".join(r) + " \\\\" for r in rows]
lines.insert(mid, "\\midrule")
yaz("tablo2_replikasyon.tex", f"""% ev: L.bpr.quickstart.* L.bpr.readme.* L.replikasyon.kabul_* R.bprqs.* R.bpr.* (en iyi epoch ort+-std: R.*.best_epoch.s*)
\\begin{{table}}[!htbp]
\\centering\\small\\setlength{{\\tabcolsep}}{{3pt}}
\\caption{{BPR replikasyonu, doğrulama bölümü ($n$: tohum sayısı; parantez içi: tohumlar arası std). $^{{\\dagger}}$Literatürden alınmıştır, aynı koşulda üretilmemiştir. Farklar anlamlı olmadığından renk kodu yoktur.}}\\label{{tab:replikasyon}}
\\begin{{tabularx}}{{\\textwidth}}{{@{{}}>{{\\raggedright\\arraybackslash}}X c c c c c c@{{}}}}
\\toprule
Kaynak / yapılandırma & $n$ & Recall@10 & NDCG@10 & MRR@10 & Hit@10 & \\begin{{tabular}}[c]{{@{{}}c@{{}}}}En iyi\\\\epoch\\end{{tabular}} \\\\
\\midrule
{chr(10).join(lines)}
\\botrule
\\end{{tabularx}}
\\end{{table}}
""")

# ------------------------------------------------------------------ Tablo 3: varsayılan eksen (Tur 1)
CUR[0] = "tablo3_varsayilan.tex"
SEEDS = [2020, 2021, 2022, 2023, 2024]
BS = "\\"  # tek ters bölü


def h2(a, b):
    return BS + "begin{tabular}[c]{@{}c@{}}" + a + BS + BS + b + BS + "end{tabular}"


# sütun tanımı (S8): (başlık, ort_id, p_id (BPR'a karşı eşleştirilmiş), yon, basamak)
SUTUN = [
    (h2("Recall@10", ""), "V.{k}.recall@10.ort", "V.esl.{k}_eksi_bpr.recall@10.p_t", "yuksek", 4),
    (h2("NDCG@10", ""), "V.{k}.ndcg@10.ort", "V.esl.{k}_eksi_bpr.ndcg@10.p_t", "yuksek", 4),
    (h2("Kapsama", "@10"), "V.kir.{k}.populerlik.oneri.coverage@10", "V.kirseed.esl.{k}_eksi_bpr.oneri.coverage@10.p_t", "yuksek", 3),
    (h2("Kuyruk-" + BS + "%80", "isabeti"), "V.kir.{k}.isabet_oge.kuyruk80.valid_isabet_orani", "V.kirseed.esl.{k}_eksi_bpr.kuyruk80.valid_isabet_orani.p_t", "yuksek", 4),
    (h2("Head-" + BS + "%20", "isabeti"), "V.kir.{k}.isabet_oge.head20.valid_isabet_orani", "V.kirseed.esl.{k}_eksi_bpr.head20.valid_isabet_orani.p_t", "yuksek", 4),
]
POP_ID = {"V.{k}.recall@10.ort": "V.kir.{k}.genel.tum.recall@10", "V.{k}.ndcg@10.ort": "V.kir.{k}.genel.tum.ndcg@10"}
lines = []
tablo_bas()
for k, ad in [("bpr", "BPR (referans)"), ("itemknn", "ItemKNN"), ("neumf", "NeuMF"), ("lightgcn", "LightGCN"), ("pop", "Pop (analitik)")]:
    ana, alt = [ad.split(" (")[0]], ["(" + ad.split(" (")[1] if " (" in ad else ""]
    for (_, oid, pid, yon, n) in SUTUN:
        if k == "pop":
            oid = POP_ID.get(oid, oid)
        kk = e(oid.format(k=k))
        metin = f4(kk["deger"], n)
        if k not in ("bpr", "pop"):  # referans ve analitik satır nötr
            metin, _ = renk(metin, kk["deger"] - e(oid.format(k="bpr"))["deger"], pid.format(k=k), yon)
        ana.append(metin); alt.append(f"({f4(kk['std'], n)})")
    if k in ("bpr", "pop"):
        ana.append("--"); alt.append("")
    else:
        fk, pk = e(f"V.esl.{k}_eksi_bpr.recall@10.fark"), e(f"V.esl.{k}_eksi_bpr.recall@10.p_t")
        dm, isr = renk(f"${fk['deger']:+.4f}$", fk["deger"], f"V.esl.{k}_eksi_bpr.recall@10.p_t", "yuksek")
        ana.append(dm); alt.append("(" + isaretle(f"$p={pfmt(pk['deger'])}$", isr) + ")")
    if k == "pop":
        lines.append(BS + "midrule")
    lines += [" & ".join(ana) + " " + BS + BS, " & ".join(alt) + " " + BS + BS]
lg = ", ".join(f"{f4(e(f'V.lightgcn.recall@10.s{s}')['deger'])} ({e(f'V.lightgcn.best_epoch.s{s}')['deger']})" for s in SEEDS)
lines += [BS + "midrule", BS + "multicolumn{7}{@{}>{" + BS + "raggedright" + BS + "arraybackslash}p{" + BS + "dimexpr" + BS + "textwidth" + BS + "relax}@{}}{LightGCN tohum başına Recall@10 (en iyi epoch), 2020--2024: " + lg + "} " + BS + BS]
lines += not_satiri(7, lejant=LEJANT + ": iyi/kötü")
basliklar = " & ".join(["Model"] + [s[0] for s in SUTUN] + [h2("$" + BS + "Delta$Recall@10", "")])
T3 = r"""% ev: V.*.recall@10.ort V.*.ndcg@10.ort V.kir.* V.esl.*_eksi_bpr.* V.kirseed.esl.* V.lightgcn.recall@10.s* V.lightgcn.best_epoch.s*
\begin{table}[!htbp]
\centering\small\setlength{\tabcolsep}{4pt}
\caption{Varsayılan eksen, doğrulama, 5 tohum: ortalama, altında parantez içinde std ya da eşleştirilmiş $t$-testi $p$. RENKKURALI}\label{tab:varsayilan}
\begin{tabular*}{\textwidth}{@{\extracolsep{\fill}}lcccccc@{}}
\toprule
BASLIK \\
\midrule
GOVDE
\botrule
\end{tabular*}
\end{table}
"""
yaz("tablo3_varsayilan.tex", T3.replace("RENKKURALI", renk_cumlesi()).replace("BASLIK", basliklar).replace("GOVDE", "\n".join(lines)))

# ------------------------------------------------------------------ Tablo 4: seçim metriği kolları (Tur 2, H04–H06)
CUR[0] = "tablo4_secim_metrigi.tex"
lines = []
tablo_bas()
for kod, ebeveyn, cocuk, ad in [("H04", "bpr", "bpr_r10", "BPR"), ("H06", "neumf", "neumf_r10", "NeuMF"), ("H05", "lightgcn", "lightgcn_r10", "LightGCN")]:
    eb, co = e(f"V.{ebeveyn}.recall@10.ort"), e(f"S.{cocuk}.recall@10.ort")
    pid_r, pid_m = f"S.esl.{cocuk}_eksi_ebeveyn.recall@10.p_t", f"S.esl.{cocuk}_eksi_ebeveyn.mrr@10.p_t"
    fk, pk = e(f"S.esl.{cocuk}_eksi_ebeveyn.recall@10.fark"), e(pid_r)
    ok = e(f"S.ayristirma.{cocuk}.pencere_ici_oracle_bedeli")
    fm, pmr = e(f"S.esl.{cocuk}_eksi_ebeveyn.mrr@10.fark"), e(pid_m)
    # hakem tur 2 K1: Δ_s > 0 (Tablo tab:sabir ve tab:kartlar ile aynı tanım; poz_say aşağıda tanımlı yardımcıyla aynı)
    npoz = sum(e(f"S.esl.{cocuk}_eksi_ebeveyn.recall@10.fark.s{s}")["deger"] > 0 for s in SEEDS)
    dr, ir = renk(f"${fk['deger']:+.4f}$", fk["deger"], pid_r, "yuksek")
    dmr, imr = renk(f"${fm['deger']:+.4f}$", fm["deger"], pid_m, "yuksek")
    ana = [h2(ad, f"({kod})"), f4(eb["deger"]), f4(co["deger"]), dr, f"{npoz}/5", f4(ok["deger"]), dmr]
    alt = ["", f"({f4(eb['std'])})", f"({f4(co['std'])})", "(" + isaretle(f"$p={pfmt(pk['deger'])}$", ir) + ")", "", f"({f4(ok['std'])})",
           "(" + isaretle(f"$p={pfmt(pmr['deger'])}$", imr) + ")"]
    lines += [" & ".join(ana) + " " + BS + BS, " & ".join(alt) + " " + BS + BS]
lines += not_satiri(7, lejant=LEJANT + ": iyileşme/kötüleşme")
basliklar = " & ".join(["Model", h2("Recall@10", "MRR ile"), h2("Recall@10", "Recall ile"), h2("$" + BS + "Delta$Recall@10", ""),
                        h2("$" + BS + "Delta_s>0$", "(tohum)"), h2("Seçim", "bedeli"), h2("$" + BS + "Delta$MRR@10", "")])
T4 = r"""% ev: V.*.recall@10.ort S.*_r10.recall@10.ort S.esl.*_eksi_ebeveyn.* S.esl.*_eksi_ebeveyn.recall@10.fark.s* S.ayristirma.*.pencere_ici_oracle_bedeli ST.aile.birincil ST.aile.v2 ST.S.esl.*.recall@10.p_holm_v2
\begin{table}[!htbp]
\centering\small
\caption{Seçim ölçütü MRR@10 $\to$ Recall@10 (tek değişken), doğrulama, 5 tohum, kendi ebeveynine eşleştirilmiş. RENKKURALI}\label{tab:secim}
\begin{tabular*}{\textwidth}{@{\extracolsep{\fill}}lcccccc@{}}
\toprule
BASLIK \\
\midrule
GOVDE
\botrule
\end{tabular*}
\end{table}
"""
yaz("tablo4_secim_metrigi.tex", T4.replace("RENKKURALI", renk_cumlesi()).replace("BASLIK", basliklar).replace("GOVDE", "\n".join(lines)))

# ------------------------------------------------------------------ Tablo 5: tek değişkenli zincir (Tur 2 -> Tur 4a -> Tur 3/4b)
# varsayılan (MRR, sabır 10) -> + R@10 seçimi -> + sabır 25 -> + ayarlı hp; Δ her adımda bir önceki adıma göre, aynı tohum.
# Karar (3. geçiş): LightGCN zinciri ayrı figür (Şekil 5) yerine bu tabloda tamamlanır (bkz. notes/figure-plan.md).
CUR[0] = "tablo5_sabir.tex"


def pyaz(p):
    return "$p<0.001$" if p < 0.001 else f"$p={p:.3f}$"


def ep_aralik(ids):
    v = [e(i)["deger"] for i in ids]
    return f"{min(v)}--{max(v)}"


def poz_say(base):
    """Δ>0 tohum sayısı: pozitif_seed_sayisi kaydı varsa o, yoksa tohum başına fark kayıtlarından say."""
    if base + ".pozitif_seed_sayisi" in EV:
        return e(base + ".pozitif_seed_sayisi")["deger"]
    return sum(e(f"{base}.fark.s{s}")["deger"] > 0 for s in SEEDS)


ADIM = [("varsayılan", "V.{k}.recall@10.ort", None, ["V.{k}.best_epoch.s%d" % s for s in SEEDS]),
        ("+ R@10 seçimi", "S.{k}_r10.recall@10.ort", "S.esl.{k}_r10_eksi_ebeveyn.recall@10", ["S.{k}_r10.best_epoch.s%d" % s for s in SEEDS]),
        ("+ sabır 25", "P.{k}_s25.recall@10.ort", "P.esl.{k}_s25_eksi_r10.recall@10", ["P.{k}_s25.best_epoch.s%d" % s for s in SEEDS]),
        ("+ ayarlı hp", "A.{k}_ayarli.recall@10.ort", "A.esl.{k}_ayarli_eksi_s25.recall@10", ["A.{k}_ayarli.best_epoch.s%d" % s for s in SEEDS])]
lines = []
tablo_bas()
for k, ad in [("bpr", "BPR"), ("neumf", "NeuMF"), ("lightgcn", "LightGCN")]:
    if lines:
        lines.append(BS + "midrule")
    for j, (adim, oid, dbase, epids) in enumerate(ADIM):
        o = e(oid.format(k=k))
        hucre = [ad if j == 0 else "", adim, f"${f4(o['deger'])} " + BS + f"pm {f4(o['std'])}$"]
        if dbase is None:
            hucre += ["--", "--"]
        else:
            b = dbase.format(k=k)
            fk, pk = e(b + ".fark"), e(b + ".p_t")
            dm, isr = renk(f"${fk['deger']:+.4f}$", fk["deger"], b + ".p_t", "yuksek")
            hucre += [dm + " (" + isaretle(pyaz(pk["deger"]), isr) + ")", f"{poz_say(b)}/5"]
        hucre.append(ep_aralik([i.format(k=k) for i in epids]))
        lines.append(" & ".join(hucre) + " " + BS + BS)
lines += not_satiri(6, ek=["R@10: Recall@10; hp: hiperparametre."], lejant=LEJANT + ": iyileşme/kötüleşme")
basliklar = " & ".join(["Model", "Adım", "Recall@10", "$" + BS + "Delta$Recall@10 ($p$)", "$" + BS + "Delta_s>0$", "En iyi epoch"])
T5 = r"""% ev: V.*.recall@10.ort S.*_r10.recall@10.ort P.*_s25.recall@10.ort A.*_ayarli.recall@10.ort S.esl.*_r10_eksi_ebeveyn.recall@10.* P.esl.*_s25_eksi_r10.recall@10.* A.esl.*_ayarli_eksi_s25.recall@10.* *.best_epoch.s* ST.aile.birincil ST.aile.v2 ST.{S,P}.esl.*.recall@10.p_holm_v2
\begin{table}[!htbp]
\centering\small\setlength{\tabcolsep}{3pt}
\caption{Tek değişkenli zincir, doğrulama Recall@10, 5 tohum (ort.\ $\pm$ std); $\Delta$: önceki adıma eşleştirilmiş fark. RENKKURALI}\label{tab:sabir}
\begin{tabular*}{\textwidth}{@{\extracolsep{\fill}}llcccc@{}}
\toprule
BASLIK \\
\midrule
GOVDE
\botrule
\end{tabular*}
\end{table}
"""
yaz("tablo5_sabir.tex", T5.replace("RENKKURALI", renk_cumlesi()).replace("BASLIK", basliklar).replace("GOVDE", "\n".join(lines)))


# ------------------------------------------------------------------ iki eksenli tablo üreticisi (Tablo 3 doğrulama; Tablo 6 test)
def eksen_tablosu(ort_id, p_id, ref_kisa, sutunlar, pop=None):
    """ort_id(eks, kisa, m) -> kayıt id; p_id(eks, kisa, refkisa, m) -> p kaydı id; ref_kisa(eks, m) -> referans kısa adı.
    sutunlar: [(eks, m, yon)]. Hücre: ort ± std; alt satır: referansa karşı eşleştirilmiş ham p ya da 'ref.'.
    Kodlama (S8 + hakem tur 2 N1): yon'dan; yalnız Holm ailesi üyesi ve p_Holm<ALFA renklenir (renk()); referans hücresi nötr.
    pop: {m: kayıt id} verilirse altta nötr Pop referans satırı (sınanmaz; iki eksende aynı kayıt)."""
    lines = []
    for mod, ad in [("bpr", "BPR"), ("itemknn", "ItemKNN"), ("neumf", "NeuMF"), ("lightgcn", "LightGCN")]:
        ana, alt = [ad], [""]
        for eks, m, yon in sutunlar:
            kk = mod if eks == "varsayilan" else f"{mod}_ayarli"
            rk = ref_kisa(eks, m)
            o = e(ort_id(eks, kk, m))
            metin = f"${f4(o['deger'])} " + BS + f"pm {f4(o['std'])}$"
            if kk == rk:
                alt.append("ref.")
            else:
                pid = p_id(eks, kk, rk, m)
                pk = e(pid)
                ref_o = e(ort_id(eks, rk, m))
                metin, isr = renk(metin, o["deger"] - ref_o["deger"], pid, yon)
                alt.append(isaretle(pyaz(pk["deger"]), isr) if pk["deger"] is not None else "--")
            ana.append(metin)
        lines += [" & ".join(ana) + " " + BS + BS, " & ".join(alt) + " " + BS + BS + "[2pt]"]
    lines[-1] = lines[-1][:-len("[2pt]")]
    if pop:
        hucre = []
        for eks, m, yon in sutunlar:
            o = e(pop[m])
            assert o["n"] == 5 and o["yontem"].startswith("Pop"), pop[m]
            hucre.append(f"${f4(o['deger'])} " + BS + f"pm {f4(o['std'])}$")
        lines += [BS + "midrule", " & ".join(["Pop$^{" + BS + "ast}$"] + hucre) + " " + BS + BS]
    return lines


SUTUN3 = [("varsayilan", "recall@10", "yuksek"), ("varsayilan", "ndcg@10", "yuksek"), ("ayarli", "recall@10", "yuksek"), ("ayarli", "ndcg@10", "yuksek")]
KISA_REF = {"bpr-varsayilan": "bpr", "itemknn-varsayilan": "itemknn", "neumf-varsayilan": "neumf", "lightgcn-varsayilan": "lightgcn",
            "bpr-ayarli": "bpr_ayarli", "itemknn-ayarli": "itemknn_ayarli", "neumf-ayarli": "neumf_ayarli", "lightgcn-ayarli": "lightgcn_ayarli"}
EKSEN_BASLIK = (" & " + BS + "multicolumn{2}{c}{Varsayılan eksen} & " + BS + "multicolumn{2}{c}{Ayarlı eksen} " + BS + BS + "\n"
                + BS + "cmidrule(lr){2-3}" + BS + "cmidrule(l){4-5}\n"
                + "Model & Recall@10 & NDCG@10 & Recall@10 & NDCG@10")
T_EKSEN = r"""% ev: EVLISTE
\begin{table}[!htbp]
\centering\small
\caption{BASLIKMETNI}\label{ETIKET}
\begin{tabular*}{\textwidth}{@{\extracolsep{\fill}}lcccc@{}}
\toprule
BASLIK \\
\midrule
GOVDE
\botrule
\end{tabular*}
\end{table}
"""

# ------------------------------------------------------------------ Tablo 3 (NİHAİ): iki eksen, doğrulama — yeni dosya tablo3_eksenler.tex (tab:eksenler)
# Eski tablo3_varsayilan.tex (tab:varsayilan; popülerlik sütunlu varsayılan eksen) silinmez, yukarıda üretilmeye devam eder.
if "EK.ayarli.recall@10.referans" in EV:
    CUR[0] = "tablo3_eksenler.tex"
    ref3 = lambda eks, m: KISA_REF[e(f"EK.{eks}.{m}.referans")["deger"]]
    ort3 = lambda eks, kk, m: f"{'V' if eks == 'varsayilan' else 'A'}.{kk}.{m}.ort"
    p3 = lambda eks, kk, rk, m: f"EK.{eks}.{kk}_eksi_{rk}.{m}.p_t"
    tablo_bas()
    # hakem tur 2 K11/k7: Pop'un doğrulama Recall@10/NDCG@10 değeri nötr referans satırı (V.kir.pop.genel.tum.*; Pop eğitilmez, iki eksende aynı)
    govde = eksen_tablosu(ort3, p3, ref3, SUTUN3, pop={"recall@10": "V.kir.pop.genel.tum.recall@10", "ndcg@10": "V.kir.pop.genel.tum.ndcg@10"})
    govde += not_satiri(5, ek=["Hücreler: 5 tohum, ort.\\ $\\pm$ std.", "$^{\\ast}$Analitik popülerlik referansı; eğitilmez, iki eksende aynıdır, sınanmaz."])
    # Faz 5 (hakem-yeni-tur1 B8): altı modelde iki eksenin de doğrulama en iyisi EASE^R -> bu tablo ilk dört modelin kıyasıdır; ref. = dört model içinde en iyi
    cap = ("İlk dört model, doğrulama; alt satır: dört model içinde eksen en iyisine (ref.) karşı ham $p$. "
           + renk_cumlesi("\\kotu{Kırmızı eğik}", "düşük"))
    yaz("tablo3_eksenler.tex", T_EKSEN.replace("EVLISTE", "V.*.{recall,ndcg}@10.ort A.*_ayarli.{recall,ndcg}@10.ort EK.{varsayilan,ayarli}.*.referans EK.*_eksi_*.{recall,ndcg}@10.p_t ST.aile.birincil ST.aile.v2 ST.EK.*.p_holm_v2 V.kir.pop.genel.tum.{recall,ndcg}@10")
            .replace("BASLIKMETNI", cap).replace("ETIKET", "tab:eksenler").replace("BASLIK", EKSEN_BASLIK).replace("GOVDE", "\n".join(govde)))
else:
    print("UYARI: EK.ayarli.* yok (H10 eksik) -> tablo3_eksenler.tex uretilmedi")

# ------------------------------------------------------------------ Tablo 6: K5 test, iki eksen — YALNIZ 8x5 TE.* kayıtları tamamsa
# Referans = eksen içi DOĞRULAMA en iyisi (EK.*.referans; teste bakılmadan seçilir). Kısmi test verisiyle tablo ÜRETİLMEZ.
TE_GEREK = [f"TE.{mod if eks == 'varsayilan' else mod + '_ayarli'}.{m}.ort" for mod in ["bpr", "itemknn", "neumf", "lightgcn"]
            for eks in ["varsayilan", "ayarli"] for m in ["recall@10", "ndcg@10"]]
if all(i in EV for i in TE_GEREK):
    CUR[0] = "tablo6_test.tex"
    ref6 = lambda eks, m: KISA_REF[e(f"EK.{eks}.{m}.referans")["deger"]]
    ort6 = lambda eks, kk, m: f"TE.{kk}.{m}.ort"
    p6 = lambda eks, kk, rk, m: f"TE.esl.{eks}.{kk}_eksi_{rk}.{m}.p_t"
    for i in TE_GEREK:
        assert e(i)["n"] == 5 and e(i).get("bolum") == "test", i
    tablo_bas()
    govde = eksen_tablosu(ort6, p6, ref6, SUTUN3)
    govde += not_satiri(5, ek=["Hücreler: 5 tohum, ort.\\ $\\pm$ std."], lejant="\\kotu{Kırmızı eğik}: ref.'ten düşük")
    assert DURUM["aile"] == 0, "test karşılaştırmaları Holm ailesinde değil"
    # uzunluk-editoru Faz 5.5 (2026-10-11): başlık 28 -> 25 kelime ("iki eksen," ve "eksenin" düştü; sütun başlıkları eksenleri gösterir)
    # hakem tur 2 N1 + şef (2026-10-12): test p'leri düzeltilmemiş ve Holm ailesi dışı -> ham p<0.05 ile renk, caption bunu söyler
    # Faz 5 (hakem-yeni-tur1 B8): ref. = ilk dört model içinde doğrulama en iyisi (EASE^R testi tab:test-ease'de)
    cap = ("İlk dört model, test; alt satır: dört model içinde doğrulama en iyisine (ref.) karşı düzeltilmemiş $p$. "
           + renk_cumlesi())
    yaz("tablo6_test.tex", T_EKSEN.replace("EVLISTE", "TE.*.{recall,ndcg}@10.ort TE.esl.{varsayilan,ayarli}.*.p_t EK.*.referans (dogrulama referansi)")
            .replace("BASLIKMETNI", cap).replace("ETIKET", "tab:test").replace("BASLIK", EKSEN_BASLIK).replace("GOVDE", "\n".join(govde)))
else:
    n_te = sum(i in EV for i in TE_GEREK)
    print(f"tablo6_test.tex URETILMEDI: TE.* {n_te}/{len(TE_GEREK)} ozet kaydi (kismi test verisiyle tablo yok)")
# ------------------------------------------------------------------ Tablo 7: hipotez kartları + kartsız sabır kolları (hakem B4; deney-sozlesmesi D4)
# Hücreler: H.<kart>.{beklenti,tavan,karar} (DWS/hipotezler/H0x.md), ölçülen Δ = kartın karşıtlık kaydı (.fark/.p_t), Holm p = ST.<base>.recall@10.p_holm_v2 (Faz 5; önce p_holm_ana).
# Neden sütunu nitel (sayısız) özet; kaynağı kartın "Karar:" satırı (H.<kart>.karar.karar_metni). Renk: kodla() ham p (kart karar kuralıyla aynı).
if "H.H01.beklenti" in EV:
    CUR[0] = "tablo7_kartlar.tex"

    def sayi(x, n=3):
        return ("+" if x > 0 else ("-" if x < 0 else "")) + f"{abs(x):.{n}f}"

    KARTLAR = [
        ("H01", "BPR $\\to$ ItemKNN", "EK.varsayilan.itemknn_eksi_bpr", "ayırt edilemedi; eşik altı"),
        ("H02", "BPR $\\to$ NeuMF", "EK.varsayilan.neumf_eksi_bpr", "beklenen yönde; eşik altı"),
        ("H03", "BPR $\\to$ LightGCN", "EK.varsayilan.lightgcn_eksi_bpr", "varsayılan durdurma iki tohumu platoda keser (ayrım yok)"),
        ("H04", "BPR: MRR $\\to$ R@10 seçimi", "S.esl.bpr_r10_eksi_ebeveyn", "seçim bedeli; eşik altı"),
        ("H05", "LightGCN: MRR $\\to$ R@10", "S.esl.lightgcn_r10_eksi_ebeveyn", "kural yalnız platoda kesilen tohumu değiştirir; öncül çürüdü"),
        ("H06", "NeuMF: MRR $\\to$ R@10", "S.esl.neumf_r10_eksi_ebeveyn", "eşik altı; Holm sonrası anlamlı değil (seçim bedeli)"),
        ("H07", "BPR: hp + sabır 25$^{\\ast}$", "A.esl.bpr_ayarli_eksi_kart_ebeveyn", "hp adımı tek başına da ham $p<0.05$ (aile dışı)"),
        ("H08", "ItemKNN: hp", "A.esl.itemknn_ayarli_eksi_kart_ebeveyn", "kazanç eşik altı"),
        ("H09", "NeuMF: hp + sabır 25$^{\\ast}$", "A.esl.neumf_ayarli_eksi_kart_ebeveyn", "seçilen yapılandırma varsayılana komşu; eşik altı"),
        ("H10", "LightGCN: hp + sabır 25$^{\\ast}$", "A.esl.lightgcn_ayarli_eksi_r10", "öncül (katman, $\\lambda$) seçilmedi; kazanç sabır adımında"),
        # K6 (2026-10-13, şef): beşinci tur kartları; ebeveyn ayarlı BPR; Holm 30 testlik genişletilmiş ailede (ST.aile.v2)
        ("H11", "BPR$_{\\mathrm{ayarlı}}$ $\\to$ EASE$^{R}$$^{\\dagger}$", "A5.esl.ease_ayarli_eksi_bpr_ayarli", "testte de geçer (ikinci açılış)"),
        ("H12", "BPR$_{\\mathrm{ayarlı}}$ $\\to$ MultiVAE$^{\\dagger}$", "A5.esl.multivae_ayarli_eksi_bpr_ayarli", "eşik altı; seçilen deneme kesik"),
        (None, "BPR: sabır 10 $\\to$ 25", "P.esl.bpr_s25_eksi_r10", "kartsız; teşhisten sonra eklendi"),
        (None, "NeuMF: sabır 10 $\\to$ 25", "P.esl.neumf_s25_eksi_r10", "kartsız; teşhisten sonra eklendi"),
        (None, "LightGCN: sabır 10 $\\to$ 25", "P.esl.lightgcn_s25_eksi_r10", "kartsız; teşhisten sonra eklendi"),
    ]
    lines = []
    tablo_bas()
    RENKLI_KART = []
    for kart, kars, base, neden in KARTLAR:
        fk, pk = e(base + ".recall@10.fark"), e(base + ".recall@10.p_t")
        # Faz 5 (hakem-yeni-tur1 Ö1/B2): bütün satırlar TEK ön-kayıtlı birincil ailede (ST.aile.v2, 30 test); renk renk() ile p_Holm(v2)<ALFA
        ph = e(f"ST.{base}.recall@10.{HOLM_EK}")
        assert abs(ph["ham_p"] - pk["deger"]) <= 2e-3 * max(pk["deger"], 1e-4) + 1e-12, base
        assert base + ".recall@10" in AILE, base
        # hakem tur 2 N1: ham ve Holm p sütunda açık olduğundan ‡ işareti konmaz
        r0 = DURUM["renkli"]
        dhucre, _ = renk(f"${fk['deger']:+.4f}$", fk["deger"], base + ".recall@10.p_t", "yuksek")
        if DURUM["renkli"] > r0:
            RENKLI_KART.append(kart or kars)
        if kart:
            b, t, k = e(f"H.{kart}.beklenti"), e(f"H.{kart}.tavan"), e(f"H.{kart}.karar")
            ar = f"$[{sayi(b['deger'][0])},\\,{sayi(b['deger'][1])}]$"
            tv = f"$>{sayi(t['deger'])}$"
            kr = k["deger"]
        else:
            assert e("H.sabir_kollari.kart")["deger"] is False
            ar, tv, kr = "kartsız", "--", "--"
        lines.append(" & ".join([kart or "--", kars, h2(ar, tv), h2(dhucre, f"({poz_say(base + '.recall@10')}/5)"), h2(pfmt(pk["deger"]), pfmt(ph["deger"])), kr, neden])
                     + " " + BS + BS + "[1pt]")
        if kart in ("H10", "H12"):
            lines.append(BS + "midrule")
    basliklar = " & ".join(["Kart", "Karşıtlık", h2("Aralık", "tavan"), h2("$" + BS + "Delta$R@10", "($" + BS + "Delta_s>0$)"), h2("$p$", "$p_{" + BS + "text{Holm}}$"), "Karar", "Neden"])
    T7 = r"""% ev: H.H01..H10.{beklenti,tavan,karar} H.sabir_kollari.kart EK.varsayilan.*_eksi_bpr.recall@10.* S.esl.*_r10_eksi_ebeveyn.recall@10.* A.esl.*_kart_ebeveyn.recall@10.* A.esl.lightgcn_ayarli_eksi_r10.recall@10.* P.esl.*_s25_eksi_r10.recall@10.* A5.esl.{ease,multivae}_ayarli_eksi_bpr_ayarli.recall@10.* H.H11.* H.H12.* ST.aile.birincil ST.aile.v2 ST.*.recall@10.p_holm_v2
\begin{table}[!htbp]
\centering\footnotesize\setlength{\tabcolsep}{2pt}\renewcommand{\arraystretch}{0.92}
\caption{Hipotez kartları ve kartsız sabır kolları: ön-kayıtlı aralık/tavan, eşleştirilmiş doğrulama farkı (5 tohum), $p$, karar. RENKKURALI}\label{tab:kartlar}
\begin{tabularx}{\textwidth}{@{}l>{\raggedright\arraybackslash}p{2.6cm}cccc>{\raggedright\arraybackslash}X@{}}
\toprule
BASLIK \\
\midrule
GOVDE
\midrule
\multicolumn{7}{@{}>{\raggedright\arraybackslash}p{\dimexpr\textwidth\relax}@{}}{$^{\ast}$Ebeveyn \texttt{-r10} (sabır 10): karşıtlık iki değişkenlidir (hp ve sabır 25). $^{\dagger}$Beşinci tur: ebeveyn ayarlı BPR. $p_{\text{Holm}}$: bütün satırlarda ön-kayıtlı 30 testlik birincil aile. Aralık ve tavan $\Delta$R@10 cinsindendir; eşik altı: $|\Delta|<0.008$ (kart kuralı); R@10: Recall@10; hp: hiperparametre.} \\
\botrule
\end{tabularx}
\end{table}
"""
    # 7 sütun (Kart, Karşıtlık, aralık/tavan, Δ/(Δs>0), p/p_Holm, Karar, Neden); başlık/gövde sütun sayısı denetimi
    assert all(l.count(" & ") == 6 for l in lines if l != BS + "midrule")
    rk = renk_cumlesi()
    if RENKLI_KART:  # hakem-yeni-tur1 B2: renkli satır(lar) başlıkta adlandırılır ("burada yok" çelişkisi giderildi)
        rk = rk[:-1] + "; yalnız " + ", ".join(RENKLI_KART) + "."
    yaz("tablo7_kartlar.tex", T7.replace("RENKKURALI", rk).replace("BASLIK", basliklar).replace("GOVDE", "\n".join(lines)))
else:
    print("UYARI: H.* yok -> tablo7_kartlar.tex uretilmedi")
(OUT / "_kullanilan_kanit.json").write_text(json.dumps(KULLANILAN, ensure_ascii=False, indent=1), encoding="utf-8")
print("tablolar yazildi:", sorted(p.name for p in OUT.glob("*.tex")))
