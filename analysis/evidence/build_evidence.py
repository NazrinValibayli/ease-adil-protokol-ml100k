# -*- coding: utf-8 -*-
"""Kanıt defteri üreticisi — varsayilan-ayarlar-ml100k (Faz 2; 2. geçiş: Tur 2 ekleri, Tur 3 H07–H09, Tur 4a sabır; 3. geçiş 2026-10-11: H10, EK.* eksen içi, K5 test kancası kanit_test.py).

Kaynak: deney workspace'i (DWS) runs/*/.done, runs/*/progress.jsonl, runs/*/metrics.json,
sonuclar/*.csv, data/data_manifest.json, notlar/literatur-cipa.md.
YALNIZ VALIDATION: hiçbir test_ metriği okunmaz/yazılmaz (test kilidi).

Çalıştırma (Git Bash):
  python -I -X utf8 evidence/scripts/build_evidence.py
Çıktı: evidence/evidence.json (şef "durum: terk" işaretleri korunur).
"""
import csv, glob, hashlib, json, math, os, re, sys
from pathlib import Path
import numpy as np
from scipy import stats

MWS = Path(__file__).resolve().parents[2]
DWS = Path(os.environ.get("DWS", Path(__file__).resolve().parents[2]))
SEEDS = [2020, 2021, 2022, 2023, 2024]
KAYIT = []
TEST_IZIN = [False]
sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I altında betik dizini sys.path'te değil
import kanit_test  # noqa: E402  (K5 test kayıtları; kısmi veride hiçbir test sayısı üretmez)
import hakem1_ekler  # noqa: E402  (hakem turu 1 ekleri: RP/SH/BT/ST/ND/KS/LIT/D/H/DG; yalnız mevcut çıktılar)
import tur5_ekler  # noqa: E402  (K6: Tur 5 H11/H12, Holm v2, TE2.* test ikinci açılışı, KR5.* kırılım; yalnız mevcut çıktılar)
import h14_ekler  # noqa: E402  (H14 kapasite kartı: H14.*, C.kapasite.<kol>.n_param; yalnız doğrulama)
import faz5_ekler  # noqa: E402  (Faz 5 yeni makale hakem tur 1: birincil Holm ailesi v2, kapasite, MultiVAE z, H11 ikincil analiz özeti, Tur 5 maliyet)


def rel(p):
    return "DWS/" + str(Path(p).relative_to(DWS)).replace("\\", "/")


def r6(x):
    return None if x is None else float(round(float(x), 6))


def sig(x, n=4):
    return float(f"{float(x):.{n}g}")


def rec(id, metrik, yontem, deger, birim, kaynak_dosya, kaynak_konum, **kw):
    d = {"id": id, "metrik": metrik, "yontem": yontem, "veri_seti": kw.pop("veri_seti", "ml-100k"),
         "deger": deger, "birim": birim, "kaynak": kw.pop("kaynak", "yazilim"),
         "kaynak_dosya": kaynak_dosya, "kaynak_konum": kaynak_konum,
         "atif": kw.pop("atif", None), "durum": kw.pop("durum", "gecerli")}
    d.update({k: v for k, v in kw.items() if v is not None})
    assert not any(k["id"] == id for k in KAYIT), f"çift id {id}"
    # test kilidi: test metriği YALNIZ k5-test 40/40 tamamken ve yalnız TE.* önekli kayıtlarda (bkz. kanit_test.py)
    # istisna (hakem tur 1): LIT.* literatür kayıtları (kaynak=literatur) başka çalışmaların raporladığı test değerleridir; bizim test bölümümüz değil
    # Faz 2 K6 (2026-10-13): TE2.* = test İKİNCİ açılışı (k5b-test, yalnız ease-ayarli); tur5_ekler.py TEST_IZIN'i yalnız o blokta açar
    assert (TEST_IZIN[0] and id.startswith(("TE.", "TE2."))) or (id.startswith("LIT.") and d["kaynak"] == "literatur") or not re.search(r"test_?(recall|ndcg|mrr|hit|precision|score)", metrik.lower() + id.lower()), \
        f"test metrigi yasak: {id}"
    KAYIT.append(d)


def done(run):
    return json.loads((DWS / "runs" / run / ".done").read_text(encoding="utf-8"))


def prog(run):
    p = DWS / "runs" / run / "progress.jsonl"
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def csv_satir(path, kosul):
    """kosul(dict)->bool; (satir_no 1-tabanli, satir) döndürür; tam 1 eşleşme zorunlu."""
    with open(path, encoding="utf-8") as f:
        r = list(csv.DictReader(f))
    hits = [(i + 2, row) for i, row in enumerate(r) if kosul(row)]
    assert len(hits) == 1, f"{path}: {len(hits)} eşleşme"
    return hits[0]


def secilen_kosum(var, seed, kesim):
    """hata_analizi.py::gecerli_kosum ile aynı kural: rc=0 + metrics.json olan EN SON koşum (id[:15] <= kesim)."""
    sec = None
    for a in sorted(glob.glob(str(DWS / "runs" / f"*_{var}_s{seed}"))):
        d = Path(a)
        if d.name[:15] > kesim:
            continue
        try:
            dn = json.loads((d / ".done").read_text(encoding="utf-8"))
        except Exception:
            continue
        if int(dn.get("rc", 1)) == 0 and (d / "metrics.json").exists():
            sec = d.name
    assert sec, (var, seed)
    return sec


def recbole_oynat(P, anahtar, sabir):
    """RecBole 1.2.1 utils.early_stopping birebir: value >= best -> güncelle (eşitlikte SON epoch);
    aksi hâlde cur_step+=1, cur_step > sabir -> dur. Döner: (secilen_satir, durma_satir) ya da durma yoksa None."""
    best, cur, sec = -math.inf, 0, None
    for i, row in enumerate(P):
        v = row[anahtar]
        if v >= best:
            best, cur, sec = v, 0, i
        else:
            cur += 1
            if cur > sabir:
                return sec, i
    return sec, None


MODEL_AD = {"baseline": "BPR (quick-start test.yaml)", "bpr-varsayilan": "BPR", "itemknn-varsayilan": "ItemKNN",
            "neumf-varsayilan": "NeuMF", "lightgcn-varsayilan": "LightGCN", "pop": "Pop (analitik)",
            "bpr-varsayilan-r10": "BPR (secim R@10)", "neumf-varsayilan-r10": "NeuMF (secim R@10)",
            "lightgcn-varsayilan-r10": "LightGCN (secim R@10)", "itemknn-varsayilan-r10": "ItemKNN (secim R@10)",
            "bpr-varsayilan-r10-s25": "BPR (R@10, sabir 25)", "neumf-varsayilan-r10-s25": "NeuMF (R@10, sabir 25)",
            "lightgcn-varsayilan-r10-s25": "LightGCN (R@10, sabir 25)",
            "bpr-ayarli": "BPR (ayarli)", "itemknn-ayarli": "ItemKNN (ayarli)", "neumf-ayarli": "NeuMF (ayarli)",
            "lightgcn-ayarli": "LightGCN (ayarli)"}
KISA = {"baseline": "bprqs", "bpr-varsayilan": "bpr", "itemknn-varsayilan": "itemknn", "neumf-varsayilan": "neumf",
        "lightgcn-varsayilan": "lightgcn", "pop": "pop", "bpr-varsayilan-r10": "bpr_r10",
        "neumf-varsayilan-r10": "neumf_r10", "lightgcn-varsayilan-r10": "lightgcn_r10", "itemknn-varsayilan-r10": "itemknn_r10",
        "bpr-varsayilan-r10-s25": "bpr_s25", "neumf-varsayilan-r10-s25": "neumf_s25", "lightgcn-varsayilan-r10-s25": "lightgcn_s25",
        "bpr-ayarli": "bpr_ayarli", "itemknn-ayarli": "itemknn_ayarli", "neumf-ayarli": "neumf_ayarli", "lightgcn-ayarli": "lightgcn_ayarli"}

# ---------------------------------------------------------------- (a) veri / split
DM = DWS / "data" / "data_manifest.json"
dm = json.loads(DM.read_text(encoding="utf-8"))
vd = dm["veri_denetim"]
dg = vd["dagilim_filtre_sonrasi"]
for k, m, b in [("kullanici", "kullanici_sayisi", ""), ("oge", "oge_sayisi", ""), ("etkilesim", "etkilesim_sayisi", ""),
                ("yogunluk", "yogunluk", "oran"), ("seyreklik", "seyreklik", "oran"),
                ("oge_sayisi_etkilesim_1", "tek_etkilesimli_oge_sayisi", ""),
                ("en_populer_%20_oge_payi", "en_populer_yuzde20_oge_etkilesim_payi", "oran"),
                ("en_populer_%10_oge_payi", "en_populer_yuzde10_oge_etkilesim_payi", "oran"),
                ("oge_populerligi_gini", "oge_populerligi_gini", ""), ("kullanici_aktivitesi_gini", "kullanici_aktivitesi_gini", "")]:
    rec(f"D.{m}", m, "-", dg[k], b, rel(DM), f"veri_denetim.dagilim_filtre_sonrasi.{k}")
for grp, ad in [("kullanici_basina_etkilesim", "kullanici_basina_etkilesim"), ("oge_populerligi", "oge_basina_etkilesim")]:
    for s in ["min", "medyan", "ortalama", "max"]:
        rec(f"D.{ad}.{s}", f"{ad}_{s}", "-", dg[grp][s], "etkilesim", rel(DM), f"veri_denetim.dagilim_filtre_sonrasi.{grp}.{s}")
rd = dm["veri_hazirla"]["tutarlilik"]["rating_dagilimi"]
for k, v in rd.items():
    rec(f"D.rating_{k}", f"puan_{k}_sayisi", "-", v, "etkilesim", rel(DM), f"veri_hazirla.tutarlilik.rating_dagilimi.{k}")
rec("D.tarih_min_utc", "ilk_etkilesim_tarihi", "-", dm["veri_hazirla"]["tutarlilik"]["tarih_min_utc"], "UTC", rel(DM), "veri_hazirla.tutarlilik.tarih_min_utc")
rec("D.tarih_max_utc", "son_etkilesim_tarihi", "-", dm["veri_hazirla"]["tutarlilik"]["tarih_max_utc"], "UTC", rel(DM), "veri_hazirla.tutarlilik.tarih_max_utc")
rb = vd["recbole_dataset"]
rec("D.recbole_user_num_pad", "recbole_kullanici_sayisi_PAD_dahil", "-", rb["user_num_PAD_dahil"], "", rel(DM), "veri_denetim.recbole_dataset.user_num_PAD_dahil")
rec("D.recbole_item_num_pad", "recbole_oge_sayisi_PAD_dahil", "-", rb["item_num_PAD_dahil"], "", rel(DM), "veri_denetim.recbole_dataset.item_num_PAD_dahil")
sp = vd["split_RO_seed2020"]
for bol in ["train", "valid", "test"]:
    for k in ["etkilesim", "oran", "kullanici", "oge"]:
        rec(f"D.split2020.{bol}.{k}", f"split_{bol}_{k}", "-", sp[bol][k], "oran" if k == "oran" else "",
            rel(DM), f"veri_denetim.split_RO_seed2020.{bol}.{k}", aciklama="RS 8:1:1, RO, kullaniciya gore gruplu, seed 2020 (bolum boyutu; test METRIGI degil)")
    if "trainde_olmayan_oge_etkilesimi" in sp[bol]:
        rec(f"D.split2020.{bol}.soguk_oge_etk", f"split_{bol}_trainde_olmayan_oge_etkilesimi", "-", sp[bol]["trainde_olmayan_oge_etkilesimi"], "etkilesim",
            rel(DM), f"veri_denetim.split_RO_seed2020.{bol}.trainde_olmayan_oge_etkilesimi")
sz = vd["sizinti_RO_seed2020"]
for k, v in sz["cift_cakisma"].items():
    rec(f"D.sizinti2020.cift_cakisma.{k.replace('∩', '_')}", f"cift_cakisma_{k}", "-", v, "cift", rel(DM), f"veri_denetim.sizinti_RO_seed2020.cift_cakisma.{k}")
for bol in ["valid_vs_train", "test_vs_train"]:
    rec(f"D.sizinti2020.{bol}.oran_once", f"zamansal_sizinti_payi_{bol}", "RO", sz[bol]["oran_once"], "oran", rel(DM),
        f"veri_denetim.sizinti_RO_seed2020.{bol}.oran_once", aciklama="kullanicinin son train etkilesiminden ONCE olan hedef etkilesim payi")
    rec(f"D.sizinti2020.{bol}.etkilenen_kullanici", f"zamansal_sizinti_etkilenen_kullanici_{bol}", "RO", sz[bol]["etkilenen_kullanici"], "kullanici", rel(DM),
        f"veri_denetim.sizinti_RO_seed2020.{bol}.etkilenen_kullanici")
szt = vd["sizinti_TO_user"]["test_vs_train"]
rec("D.sizinti_TOuser.test_vs_train.oran_once", "zamansal_sizinti_payi_test_vs_train", "TO-user", szt["oran_once"], "oran", rel(DM), "veri_denetim.sizinti_TO_user.test_vs_train.oran_once")
rec("D.sizinti_TOuser.test_vs_train.n_once", "zamansal_sizinti_sayisi_test_vs_train", "TO-user", szt["kullanicinin_son_train_etkilesiminden_ONCE"], "etkilesim", rel(DM),
    "veri_denetim.sizinti_TO_user.test_vs_train.kullanicinin_son_train_etkilesiminden_ONCE")
for i, row in enumerate(vd["seed_split_bagimliligi_RO"]):
    s = row["seed"]
    rec(f"D.seedsplit.s{s}.test_once_orani", "zamansal_sizinti_payi_test_vs_train", "RO", row["test_once_orani"], "oran", rel(DM), f"veri_denetim.seed_split_bagimliligi_RO[{i}].test_once_orani", seed=s)
    if s != 2020:
        rec(f"D.seedsplit.s{s}.test_jaccard_2020", "test_jaccard_seed2020_ile", "RO", row["test_jaccard_2020"], "", rel(DM), f"veri_denetim.seed_split_bagimliligi_RO[{i}].test_jaccard_2020", seed=s)
        rec(f"D.seedsplit.s{s}.train_jaccard_2020", "train_jaccard_seed2020_ile", "RO", row["train_jaccard_2020"], "", rel(DM), f"veri_denetim.seed_split_bagimliligi_RO[{i}].train_jaccard_2020", seed=s)
for k in ["min", "max", "ortalama"]:
    rec(f"D.seed_ciftleri_test_jaccard.{k}", f"seed_ciftleri_test_jaccard_{k}", "RO", vd["seed_ciftleri_test_jaccard"][k], "", rel(DM), f"veri_denetim.seed_ciftleri_test_jaccard.{k}")

# ---------------------------------------------------------------- (b) literatür çıpası
LC = DWS / "notlar" / "literatur-cipa.md"
lc_lines = LC.read_text(encoding="utf-8").splitlines()
assert "0.2195" in lc_lines[38] and "0.2169" in lc_lines[76], "literatur-cipa satirlari kaydi"
for (ad, satir, atif, vals, ek) in [
        ("quickstart", 39, "recbole_2025_quickstart", {"recall@10": 0.2195, "mrr@10": 0.3871, "ndcg@10": 0.2344, "hit@10": 0.7582}, {"best_epoch": 85, "durma_epoch": 96}),
        ("readme", 77, "recbole_2025_v121", {"recall@10": 0.2169, "mrr@10": 0.4005, "ndcg@10": 0.235, "hit@10": 0.7582}, {"best_epoch": 52})]:
    cells = [c.strip().strip("*") for c in lc_lines[satir - 1].split("|")[2:7]]
    for (m, v), c in zip(vals.items(), cells):
        assert abs(float(c) - v) < 1e-9, (ad, m, c)
        rec(f"L.bpr.{ad}.valid_{m}", f"valid_{m}", "BPR (RecBole quick-start)", v, "", rel(LC), f"satir {satir}, best valid satiri",
            kaynak="literatur", atif=atif, kosul="RecBole resmi BPR ml-100k logu, RS 8:1:1 RO full, seed 2020, tek kosum",
            not_="Ayni kosulda uretilmedi; kendi olcumlerimizle ayni tabloda yan yana sayisal karsilastirma olarak KONMAZ (replikasyon capasi olarak anilir)")
    for m, v in ek.items():
        rec(f"L.bpr.{ad}.{m}", m, "BPR (RecBole quick-start)", v, "epoch", rel(LC), f"satir {43 if ad == 'quickstart' else 77}",
            kaynak="literatur", atif=atif)
rec("L.replikasyon.tolerans", "replikasyon_toleransi_mutlak", "-", 0.015, "", "DWS/sonuclar/replikasyon.md", "tablo satiri 'Tolerans (mutlak)'",
    aciklama="on-kayitli kapi parametresi (protokol); kabul araligi [0.2169-0.015, 0.2195+0.015]")
rec("L.replikasyon.kabul_alt", "replikasyon_kabul_alt", "-", 0.2019, "", "DWS/sonuclar/replikasyon.md", "tablo satiri 'Tolerans (mutlak)'", turetilmis="0.2169 - 0.015")
rec("L.replikasyon.kabul_ust", "replikasyon_kabul_ust", "-", 0.2345, "", "DWS/sonuclar/replikasyon.md", "tablo satiri 'Tolerans (mutlak)'", turetilmis="0.2195 + 0.015")

# ---------------------------------------------------------------- yardımcı: seed bazlı koşum kayıtları
METR = ["valid_recall@10", "valid_ndcg@10", "valid_mrr@10", "valid_hit@10"]


def seed_kayitlari(onek, var, runs, eksen, kuyruk_notu, uyari=None):
    vals = {m: [] for m in METR}
    for s, run in zip(SEEDS, runs):
        dn = done(run); assert int(dn["rc"]) == 0
        mt = dn["metrics"]
        assert mt["seed"] == s or str(mt["seed"]) == str(s)
        for m in METR:
            vals[m].append(mt[m])
            rec(f"{onek}.{KISA[var]}.{m.replace('valid_', '')}.s{s}", m, MODEL_AD[var], mt[m], "", rel(DWS / "runs" / run / ".done"),
                f"metrics.{m}", run_ids=[run], seed=s, eksen=eksen)
        for m, b in [("best_epoch", "epoch"), ("epoch_sayisi", "epoch")]:
            rec(f"{onek}.{KISA[var]}.{m}.s{s}", m, MODEL_AD[var], mt[m], b, rel(DWS / "runs" / run / ".done"), f"metrics.{m}", run_ids=[run], seed=s, eksen=eksen)
        rec(f"{onek}.{KISA[var]}.sure_sn.s{s}", "kosum_suresi", MODEL_AD[var], dn["sure_sn"], "s", rel(DWS / "runs" / run / ".done"), "sure_sn", run_ids=[run], seed=s, eksen=eksen)
    for m in METR:
        a = np.array(vals[m])
        rec(f"{onek}.{KISA[var]}.{m.replace('valid_', '')}.ort", m, MODEL_AD[var], r6(a.mean()), "", ";".join(rel(DWS / "runs" / r / ".done") for r in runs),
            f"metrics.{m}, n=5 seed ortalamasi", std=r6(a.std(ddof=1)), n=5, run_ids=list(runs), eksen=eksen, hesap="ort, std(ddof=1)", uyari=uyari, not_=kuyruk_notu)
    return vals


# ---------------------------------------------------------------- (c) K3 replikasyon
K3 = {"baseline": ["20261009-235720_baseline_s2020", "20261009-235812_baseline_s2021", "20261010-000524_baseline_s2022",
                   "20261010-000604_baseline_s2023", "20261010-000014_baseline_s2024"],
      "bpr-varsayilan": ["20261010-000058_bpr-varsayilan_s2020", "20261010-000144_bpr-varsayilan_s2021", "20261010-000238_bpr-varsayilan_s2022",
                         "20261010-000311_bpr-varsayilan_s2023", "20261010-000419_bpr-varsayilan_s2024"]}
for var in K3:
    assert [secilen_kosum(var, s, "20261010-001000") for s in SEEDS] == K3[var]
    seed_kayitlari("R", var, K3[var], "replikasyon (K3)", "kuyruk k3-baseline (+k3-baseline-tekrar)")
for run in ["20261009-235910_baseline_s2022", "20261009-235943_baseline_s2023"]:
    dn = done(run)
    rec(f"R.altyapi_ariza.{run[-5:]}", "kosum_rc", "BPR (quick-start test.yaml)", dn["rc"], "", rel(DWS / "runs" / run / ".done"), "rc", run_ids=[run],
        aciklama="WinError 5 altyapi arizasi; elendi, k3-baseline-tekrar ile yeniden kosuldu")
HE = DWS / "results" / "hata-analizi-eslesmis.csv"
for (a, b), m in [(("baseline", "bpr-varsayilan"), "recall@10"), (("baseline", "bpr-varsayilan"), "ndcg@10"),
                  (("baseline", "pop"), "recall@10"), (("baseline", "pop"), "ndcg@10"), (("bpr-varsayilan", "pop"), "recall@10")]:
    ln, row = csv_satir(HE, lambda r: r["karsilastirma"] == f"{a} - {b}" and r["seed"] == "seed-duzeyi" and r["metrik"] == m)
    base = f"R.esl.{KISA[a]}_eksi_{KISA[b]}.{m}"
    src = rel(HE)
    rec(base + ".fark", f"esl_fark_{m}", f"{MODEL_AD[a]} - {MODEL_AD[b]}", sig(row["ort_fark"]), "", src, f"satir {ln}, sutun ort_fark", std=sig(row["sd_fark"]), n=5, std_anlami="sd_fark")
    rec(base + ".p_t", f"esl_t_p_{m}", f"{MODEL_AD[a]} - {MODEL_AD[b]}", sig(row["p_t"]), "", src, f"satir {ln}, sutun p_t", n=5)
    rec(base + ".p_wilcoxon", f"wilcoxon_p_{m}", f"{MODEL_AD[a]} - {MODEL_AD[b]}", sig(row["p_wilcoxon"]), "", src, f"satir {ln}, sutun p_wilcoxon", n=5,
        not_="n=5'te iki yonlu Wilcoxon'un ulasabilecegi en kucuk p 0.0625")

# ---------------------------------------------------------------- (d) K3.5 hata analizi ana sayıları
HK = DWS / "results" / "hata-analizi-kirilim.csv"
HA_SEC = [("genel", "tum", "recall@10"), ("genel", "tum", "ndcg@10"), ("genel", "tum", "hit@10"),
          ("populerlik", "oneri", "head20_payi"), ("populerlik", "oneri", "coverage@10"), ("populerlik", "oneri", "maruziyet_gini"),
          ("populerlik", "oneri", "ort_train_pop"), ("populerlik", "valid_gercek", "head20_payi"), ("populerlik", "valid_gercek", "ort_train_pop"),
          ("populerlik", "oneri/valid", "pop_yanlilik_orani"),
          ("isabet_oge", "kuyruk80", "valid_isabet_orani"), ("isabet_oge", "head20", "valid_isabet_orani"),
          ("isabet_oge", "kuyruk80", "kacirilanlarin_kuyruk_payi"), ("isabet_oge", "kuyruk80", "isabetlerin_kuyruk_payi")]
for q in ["Q1_seyrek", "Q2", "Q3", "Q4_yogun"]:
    for m in ["recall@10", "ndcg@10", "hit@10", "recall/tavan", "n_train_medyan", "n_valid_ort"]:
        HA_SEC.append(("aktivite_ceyrek", q, m))


def kirilim_kaydet(onek, path, modeller, secim, eksen):
    for mod in modeller:
        for (bol, grp, m) in secim:
            try:
                ln, row = csv_satir(path, lambda r: r["bolum"] == bol and r["grup"] == grp and r["model"] == mod and r["metrik"] == m)
            except AssertionError:
                continue
            id = f"{onek}.{KISA[mod]}.{bol}.{grp}.{m}".replace("/", "_per_")
            rec(id, f"{bol}:{grp}:{m}", MODEL_AD[mod], r6(row["ort"]), "", rel(path), f"satir {ln}, sutun ort/std", std=r6(row["std"]),
                n=int(row["n_seed"]), n_birim_ort=r6(row["n_birim_ort"]), eksen=eksen)


kirilim_kaydet("HA", HK, ["baseline", "bpr-varsayilan", "pop"], HA_SEC, "replikasyon (K3.5 hata analizi)")
# Q1'de sıfır isabet payı = 1 - Hit@10 (türetilmiş)
for mod in ["baseline", "bpr-varsayilan"]:
    hit = next(k for k in KAYIT if k["id"] == f"HA.{KISA[mod]}.aktivite_ceyrek.Q1_seyrek.hit@10")
    rec(f"HA.{KISA[mod]}.Q1_sifir_isabet_payi", "Q1_seyrek:sifir_isabet_payi", MODEL_AD[mod], r6(1 - hit["deger"]), "oran", hit["kaynak_dosya"], hit["kaynak_konum"],
        turetilmis=f"1 - {hit['id']}", kaynak_idler=[hit["id"]])
HO = DWS / "results" / "hata-analizi-ozet.json"
ho = json.loads(HO.read_text(encoding="utf-8"))
rec("HA.bprqs_bolu_pop.recall", "recall@10_orani_baseline_bolu_pop", "BPR (quick-start) / Pop", r6(ho["turetilmis"]["baseline_div_pop_recall"]), "kat", rel(HO), "turetilmis.baseline_div_pop_recall")
rec("HA.pop_payi_bprqs.recall", "pop_recall_payi_baseline", "Pop / BPR (quick-start)", r6(ho["turetilmis"]["pop_payi_baseline_recall"]), "oran", rel(HO), "turetilmis.pop_payi_baseline_recall")

# ---------------------------------------------------------------- (e) Tur 1 varsayılan eksen
T1_KESIM = "20261010-074000"
T1 = {}
T1_BEKLENEN = {
    "bpr-varsayilan": ["20261010-041437_bpr-varsayilan_s2020", "20261010-042012_bpr-varsayilan_s2021", "20261010-043003_bpr-varsayilan_s2022",
                       "20261010-044137_bpr-varsayilan_s2023", "20261010-000419_bpr-varsayilan_s2024"],
    "itemknn-varsayilan": ["20261010-041424_itemknn-varsayilan_s2020", "20261010-041959_itemknn-varsayilan_s2021", "20261010-042950_itemknn-varsayilan_s2022",
                           "20261010-044124_itemknn-varsayilan_s2023", "20261010-073407_itemknn-varsayilan_s2024"],
    "neumf-varsayilan": ["20261010-041523_neumf-varsayilan_s2020", "20261010-042105_neumf-varsayilan_s2021", "20261010-043037_neumf-varsayilan_s2022",
                         "20261010-044245_neumf-varsayilan_s2023", "20261010-073420_neumf-varsayilan_s2024"],
    "lightgcn-varsayilan": ["20261010-041805_lightgcn-varsayilan_s2020", "20261010-042253_lightgcn-varsayilan_s2021", "20261010-043243_lightgcn-varsayilan_s2022",
                            "20261010-073138_lightgcn-varsayilan_s2023", "20261010-073549_lightgcn-varsayilan_s2024"]}
LGCN_UYARI = ("Beklenti ihlali (H03 'varsayilan eksende LightGCN >= BPR' tutmadi; beklenti-ihlali katalogu: yon/sonuc beklentinin tersi). "
              "Mekanizma teshisle olculdu (T.* kayitlari): MRR@10 + sabir 10 erken plato kesmesi; bimodal (best_epoch 14-18 vs 79-119). "
              "Ort+-std tek basina verilmez; seed basina deger ve durma epochu yanina yazilir.")
for var, beklenen in T1_BEKLENEN.items():
    runs = [secilen_kosum(var, s, T1_KESIM) for s in SEEDS]
    assert runs == beklenen, (var, runs)
    T1[var] = seed_kayitlari("V", var, runs, "varsayilan (Tur 1)", "kuyruk tur1-v2 / tur1-v2-devam (+K3 s2024 BPR, bit-bit ayni tekrar)",
                             uyari=LGCN_UYARI if var == "lightgcn-varsayilan" else None)
TE = DWS / "results" / "tur1-eslesmis.csv"
TK = DWS / "results" / "tur1-kirilim.csv"
TS = DWS / "results" / "tur1-kirilim-seed.csv"
for var in ["itemknn-varsayilan", "neumf-varsayilan", "lightgcn-varsayilan"]:
    for m in ["recall@10", "ndcg@10"]:
        ln, row = csv_satir(TE, lambda r: r["karsilastirma"] == f"{var} - bpr-varsayilan" and r["seed"] == "seed-duzeyi" and r["metrik"] == m)
        # çapraz doğrulama: .done değerlerinden yeniden hesap
        a = np.array(T1[var]["valid_" + m]); b = np.array(T1["bpr-varsayilan"]["valid_" + m])
        assert abs((a - b).mean() - float(row["ort_fark"])) < 2e-4, (var, m)
        base = f"V.esl.{KISA[var]}_eksi_bpr.{m}"
        uy = LGCN_UYARI if var == "lightgcn-varsayilan" else None
        rec(base + ".fark", f"esl_fark_{m}", f"{MODEL_AD[var]} - BPR", sig(row["ort_fark"]), "", rel(TE), f"satir {ln}, sutun ort_fark", std=sig(row["sd_fark"]),
            n=5, std_anlami="sd_fark", eksen="varsayilan (Tur 1)", uyari=uy)
        rec(base + ".p_t", f"esl_t_p_{m}", f"{MODEL_AD[var]} - BPR", sig(row["p_t"]), "", rel(TE), f"satir {ln}, sutun p_t", n=5, eksen="varsayilan (Tur 1)")
        rec(base + ".p_wilcoxon", f"wilcoxon_p_{m}", f"{MODEL_AD[var]} - BPR", sig(row["p_wilcoxon"]), "", rel(TE), f"satir {ln}, sutun p_wilcoxon", n=5, eksen="varsayilan (Tur 1)")
        rec(base + ".pozitif_seed_payi", f"esl_fark_pozitif_seed_payi_{m}", f"{MODEL_AD[var]} - BPR", sig(row["pay_A_iyi"]), "oran", rel(TE), f"satir {ln}, sutun pay_A_iyi", n=5, eksen="varsayilan (Tur 1)")
for var in ["bpr-varsayilan", "itemknn-varsayilan", "neumf-varsayilan", "lightgcn-varsayilan"]:
    ln, row = csv_satir(TE, lambda r: r["karsilastirma"] == f"{var} - pop" and r["seed"] == "seed-duzeyi" and r["metrik"] == "recall@10")
    rec(f"V.esl.{KISA[var]}_eksi_pop.recall@10.fark", "esl_fark_recall@10", f"{MODEL_AD[var]} - Pop", sig(row["ort_fark"]), "", rel(TE), f"satir {ln}, sutun ort_fark",
        std=sig(row["sd_fark"]), n=5, eksen="varsayilan (Tur 1)")
    rec(f"V.esl.{KISA[var]}_eksi_pop.recall@10.p_t", "esl_t_p_recall@10", f"{MODEL_AD[var]} - Pop", sig(row["p_t"]), "", rel(TE), f"satir {ln}, sutun p_t", n=5, eksen="varsayilan (Tur 1)")
T1_SEC = [("genel", "tum", "recall@10"), ("genel", "tum", "ndcg@10"), ("genel", "tum", "hit@10"),
          ("populerlik", "oneri", "head20_payi"), ("populerlik", "oneri", "coverage@10"), ("populerlik", "oneri", "maruziyet_gini"),
          ("populerlik", "oneri/valid", "pop_yanlilik_orani"),
          ("isabet_oge", "kuyruk80", "valid_isabet_orani"), ("isabet_oge", "head20", "valid_isabet_orani"),
          ("isabet_oge", "kuyruk80", "kacirilanlarin_kuyruk_payi"),
          ("aktivite_ceyrek", "Q1_seyrek", "hit@10"), ("aktivite_ceyrek", "Q1_seyrek", "recall@10"), ("aktivite_ceyrek", "Q4_yogun", "recall@10")]
kirilim_kaydet("V.kir", TK, ["bpr-varsayilan", "itemknn-varsayilan", "neumf-varsayilan", "lightgcn-varsayilan", "pop"], T1_SEC, "varsayilan (Tur 1)")
# seed başına popülerlik kırılımı (Şekil 4) + BPR'a karşı eşleştirilmiş t
seedrows = list(csv.DictReader(open(TS, encoding="utf-8")))
for (bol, grp, m) in [("populerlik", "oneri", "coverage@10"), ("populerlik", "oneri", "head20_payi"),
                      ("isabet_oge", "kuyruk80", "valid_isabet_orani"), ("isabet_oge", "head20", "valid_isabet_orani")]:
    vv = {}
    for var in ["bpr-varsayilan", "itemknn-varsayilan", "neumf-varsayilan", "lightgcn-varsayilan", "pop"]:
        vv[var] = []
        for s in SEEDS:
            idx = [i for i, r in enumerate(seedrows) if r["bolum"] == bol and r["grup"] == grp and r["model"] == var and r["seed"] == str(s) and r["metrik"] == m]
            assert len(idx) == 1
            v = float(seedrows[idx[0]]["deger"]); vv[var].append(v)
            rec(f"V.kirseed.{KISA[var]}.{grp}.{m}.s{s}", f"{bol}:{grp}:{m}", MODEL_AD[var], r6(v), "", rel(TS), f"satir {idx[0] + 2}, sutun deger", seed=s, eksen="varsayilan (Tur 1)")
    for var in ["itemknn-varsayilan", "neumf-varsayilan", "lightgcn-varsayilan"]:
        d = np.array(vv[var]) - np.array(vv["bpr-varsayilan"])
        t, p = stats.ttest_rel(vv[var], vv["bpr-varsayilan"])
        rec(f"V.kirseed.esl.{KISA[var]}_eksi_bpr.{grp}.{m}.p_t", f"esl_t_p_{bol}:{grp}:{m}", f"{MODEL_AD[var]} - BPR", sig(p), "", rel(TS),
            f"V.kirseed.{KISA[var]}.{grp}.{m}.s* ve V.kirseed.bpr.{grp}.{m}.s* satirlari", n=5, fark_ort=r6(d.mean()), fark_sd=r6(d.std(ddof=1)),
            hesap="scipy.stats.ttest_rel (iki yonlu), seed duzeyi", eksen="varsayilan (Tur 1)")

# ---------------------------------------------------------------- (f) Tur 2 seçim metriği kolları (H04–H06)
KART = DWS / "results" / "tur2-eslesmis-kart.csv"
kart = list(csv.DictReader(open(KART, encoding="utf-8")))
T2 = {"bpr-varsayilan-r10": ("H04", "bpr-varsayilan"), "neumf-varsayilan-r10": ("H06", "neumf-varsayilan"), "lightgcn-varsayilan-r10": ("H05", "lightgcn-varsayilan")}
H05_UYARI = ("Beklenti ihlali (H05 on-kayitli mekanizma oncul 'Delta_s >= 0' curutuldu: 2/5 seed; seed duzeyinde +0.0475/+0.0410 kart esigi +0.025'i asti). "
             "Determinizm kapisi 3.3e-7 ile gecti; sonuc teshis egrilerinden onceden birebir tahmin edildi (tahlil-tur2 s4). Ort+-std dagilimi gizler; seed basina raporla.")
for cvar, (hip, evar) in T2.items():
    rows = [(i + 2, r) for i, r in enumerate(kart) if r["kart_cocuk"] == cvar]
    rows.sort(key=lambda x: int(x[1]["seed"]))
    assert [int(r["seed"]) for _, r in rows] == SEEDS
    runs_c = [r["run_cocuk"] for _, r in rows]
    for _, r in rows:
        assert r["run_ebeveyn"] == secilen_kosum(evar, int(r["seed"]), "20261010-082800") or evar == "bpr-varsayilan"
    seed_kayitlari("S", cvar, runs_c, f"secim metrigi kolu (Tur 2, {hip})", "kuyruk tur2", uyari=H05_UYARI if hip == "H05" else None)
    uy = H05_UYARI if hip == "H05" else None
    for col, m in [("valid_recall@10", "recall@10"), ("valid_ndcg@10", "ndcg@10"), ("valid_mrr@10", "mrr@10"), ("valid_hit@10", "hit@10"),
                   ("oneri:coverage@10", "coverage@10"), ("oneri:head20_payi", "head20_payi"), ("kuyruk80:valid_isabet_orani", "kuyruk80_isabet"),
                   ("Q1_seyrek:hit@10", "Q1_hit@10"), ("Q1_seyrek:recall@10", "Q1_recall@10")]:
        c = np.array([float(r[col + "_c"]) for _, r in rows]); e = np.array([float(r[col + "_e"]) for _, r in rows])
        d = np.array([float(r["d_" + col]) for _, r in rows])
        assert np.allclose(d, c - e, atol=2e-6), (cvar, col)
        t, p = stats.ttest_rel(c, e)
        lns = ",".join(str(ln) for ln, _ in rows)
        base = f"S.esl.{KISA[cvar]}_eksi_ebeveyn.{m}"
        rec(base + ".fark", f"esl_fark_{m}", f"{MODEL_AD[cvar]} - {MODEL_AD[evar]}", r6(d.mean()), "", rel(KART), f"satirlar {lns}, sutun d_{col}",
            std=r6(d.std(ddof=1)), n=5, std_anlami="sd_fark", run_ids=runs_c + [r["run_ebeveyn"] for _, r in rows], eksen=f"Tur 2 {hip}", uyari=uy if m == "recall@10" else None)
        rec(base + ".p_t", f"esl_t_p_{m}", f"{MODEL_AD[cvar]} - {MODEL_AD[evar]}", sig(p), "", rel(KART), f"satirlar {lns}, sutun {col}_c/{col}_e",
            n=5, hesap="scipy.stats.ttest_rel (iki yonlu)", eksen=f"Tur 2 {hip}")
        if m == "recall@10":
            for (ln, r), s in zip(rows, SEEDS):
                rec(f"{base}.fark.s{s}", f"esl_fark_{m}", f"{MODEL_AD[cvar]} - {MODEL_AD[evar]}", r6(float(r["d_" + col])), "", rel(KART), f"satir {ln}, sutun d_{col}",
                    seed=s, run_ids=[r["run_cocuk"], r["run_ebeveyn"]], eksen=f"Tur 2 {hip}")
            rec(base + ".nonneg_seed_sayisi", "fark_sifir_veya_pozitif_seed_sayisi", f"{MODEL_AD[cvar]} - {MODEL_AD[evar]}", int((d >= 0).sum()), "seed",
                rel(KART), f"satirlar {lns}, sutun d_{col}", n=5, eksen=f"Tur 2 {hip}")
            w = stats.wilcoxon(c, e)
            rec(base + ".p_wilcoxon", f"wilcoxon_p_{m}", f"{MODEL_AD[cvar]} - {MODEL_AD[evar]}", sig(w.pvalue), "", rel(KART), f"satirlar {lns}", n=5,
                hesap="scipy.stats.wilcoxon (iki yonlu, exact)", not_="n=5'te ulasilabilecek en kucuk p 0.0625", eksen=f"Tur 2 {hip}")
    for col, m in [("oracle_bedel_ebeveyn", "pencere_ici_oracle_bedeli"), ("durma_kaymasi", "durma_kaymasi")]:
        d = np.array([float(r[col]) for _, r in rows])
        rec(f"S.ayristirma.{KISA[cvar]}.{m}", m, MODEL_AD[evar], r6(d.mean()), "", rel(KART), f"satirlar {','.join(str(ln) for ln, _ in rows)}, sutun {col}",
            std=r6(d.std(ddof=1)), n=5, eksen=f"Tur 2 {hip}", tanim="oracle = ebeveyn penceresindeki R@10 tepesi - RecBole secimi (metrics.json); kayma = cocuk secimi - ebeveyn pencere tepesi")
    # yeniden-türetme çapraz kontrolü: oracle_bedel_ebeveyn, Z2 düzeltilmiş mantıkla aynı olmalı (aşağıda)
    T2[cvar] = (hip, evar, rows)

# ---------------------------------------------------------------- Z2 MRR seçim bedeli — DÜZELTİLMİŞ (RecBole >= kuralı)
z2_tablo = []


def z2_kosum(run):
    P = prog(run); m = json.loads((DWS / "runs" / run / "metrics.json").read_text(encoding="utf-8"))
    assert m["valid_metric"] == "MRR@10"
    if len(P) == 1:  # ItemKNN: tek epoch, erken durdurma yok
        i_sel = 0
    else:
        sel, stop = recbole_oynat(P, "valid_mrr@10", 10)
        assert P[sel]["epoch"] == m["best_epoch"], (run, P[sel]["epoch"], m["best_epoch"])
        assert stop == len(P) - 1 or (stop is None and len(P) == 300), (run, stop, len(P))
        vs = np.array([r["valid_mrr@10"] for r in P])
        assert sel == int(len(vs) - 1 - vs[::-1].argmax()), run  # = eşitlikte SON argmax
        i_sel = sel
    rcv = np.array([r["valid_recall@10"] for r in P])
    i_rec = int(rcv.argmax())
    assert abs(P[i_sel]["valid_recall@10"] - m["valid_recall@10"]) < 1e-9, run
    ilk_mrr = int(np.array([r["valid_mrr@10"] for r in P]).argmax())
    return {"run": run, "secilen_epoch": P[i_sel]["epoch"], "ilk_argmax_epoch": P[ilk_mrr]["epoch"], "recall_tepe_epoch": P[i_rec]["epoch"],
            "recall_secilen": P[i_sel]["valid_recall@10"], "recall_tepe": float(rcv.max()),
            "kayip": round(float(rcv.max()) - P[i_sel]["valid_recall@10"], 6),
            "kayip_eski": round(float(rcv.max()) - P[ilk_mrr]["valid_recall@10"], 6),
            "ndcg_kayip": round(max(r["valid_ndcg@10"] for r in P) - P[i_sel]["valid_ndcg@10"], 6),
            "ndcg_kayip_eski": round(max(r["valid_ndcg@10"] for r in P) - P[ilk_mrr]["valid_ndcg@10"], 6),
            "satir_secilen": i_sel + 1, "n_epoch": len(P)}


Z2_SETLER = [("Z.k35", "baseline", K3["baseline"], "DWS/sonuclar/hata-analizi-dinamik.csv", "hata-analizi-ozet.json"),
             ("Z.k35", "bpr-varsayilan", K3["bpr-varsayilan"], "DWS/sonuclar/hata-analizi-dinamik.csv", "hata-analizi-ozet.json"),
             ("Z.t1", "bpr-varsayilan", T1_BEKLENEN["bpr-varsayilan"], "DWS/sonuclar/tur1-dinamik.csv", "tur1-ozet.json"),
             ("Z.t1", "itemknn-varsayilan", T1_BEKLENEN["itemknn-varsayilan"], "DWS/sonuclar/tur1-dinamik.csv", "tur1-ozet.json"),
             ("Z.t1", "neumf-varsayilan", T1_BEKLENEN["neumf-varsayilan"], "DWS/sonuclar/tur1-dinamik.csv", "tur1-ozet.json"),
             ("Z.t1", "lightgcn-varsayilan", T1_BEKLENEN["lightgcn-varsayilan"], "DWS/sonuclar/tur1-dinamik.csv", "tur1-ozet.json")]
Z2_NOT = ("RecBole 1.2.1 utils.early_stopping (value >= best -> guncelle; esitlikte SON epoch) birebir yeniden oynatildi; secilen epoch her kosumda "
          "metrics.json best_epoch ve durma epochu epoch_sayisi-1 ile esit (assert). progress.jsonl degerleri RecBole'un karsilastirdigi 4 haneli yuvarlanmis degerlerdir.")
for onek, var, runs, eski_csv, eski_ozet in Z2_SETLER:
    zs = [z2_kosum(r) for r in runs]
    k = np.array([z["kayip"] for z in zs]); ke = np.array([z["kayip_eski"] for z in zs])
    srcs = ";".join(rel(DWS / "runs" / r / "progress.jsonl") for r in runs)
    base = f"{onek}.{KISA[var]}"
    eks = "replikasyon (K3.5)" if onek == "Z.k35" else "varsayilan (Tur 1)"
    rec(base + ".mrr_secim_bedeli_recall.ort", "mrr_secim_bedeli_recall@10", MODEL_AD[var], r6(k.mean()), "", srcs,
        "valid_recall@10 pencere tepesi - RecBole secimi (secilen satir = early_stopping oynatmasi)", std=r6(k.std(ddof=1)), n=5, min=r6(k.min()), max=r6(k.max()),
        run_ids=runs, hesap=Z2_NOT, eksen=eks, script="evidence/scripts/build_evidence.py::z2_kosum")
    rec(base + ".mrr_secim_bedeli_ndcg.ort", "mrr_secim_bedeli_ndcg@10", MODEL_AD[var], r6(np.mean([z["ndcg_kayip"] for z in zs])), "", srcs,
        "valid_ndcg@10 pencere tepesi - secilen", n=5, run_ids=runs, hesap=Z2_NOT, eksen=eks)
    rec(base + ".recall_mrr_seciminde.ort", "recall@10_mrr_seciminde", MODEL_AD[var], r6(np.mean([z["recall_secilen"] for z in zs])), "", srcs,
        "secilen epochta valid_recall@10", n=5, run_ids=runs, eksen=eks)
    rec(base + ".recall_tepe_gecikmesi", "recall_tepe_epoch_eksi_secilen_epoch", MODEL_AD[var], [int(z["recall_tepe_epoch"] - z["secilen_epoch"]) for z in zs], "epoch",
        srcs, "liste (seed 2020..2024); recall tepesi ilk argmax", run_ids=runs, eksen=eks)
    for z, s in zip(zs, SEEDS):
        rec(f"{base}.mrr_secim_bedeli_recall.s{s}", "mrr_secim_bedeli_recall@10", MODEL_AD[var], z["kayip"], "", rel(DWS / "runs" / z["run"] / "progress.jsonl"),
            f"satir {z['satir_secilen']} (epoch {z['secilen_epoch']}) vs tepe epoch {z['recall_tepe_epoch']}", seed=s, run_ids=[z["run"]], eksen=eks)
    z2_tablo.append((onek, var, zs))
    # ESKİ (hatalı ilk-argmax) değerler: durum terk — yalnız değişenler + özet
    if not np.allclose(k, ke):
        oz = json.loads((DWS / "results" / eski_ozet).read_text(encoding="utf-8"))["dinamik_ozet"][var]
        assert abs(oz["kayip_recall_ort"] - ke.mean()) < 1e-9
        rec(base + ".mrr_secim_bedeli_recall.ort.eski", "mrr_secim_bedeli_recall@10", MODEL_AD[var], r6(oz["kayip_recall_ort"]), "",
            f"DWS/sonuclar/{eski_ozet}", f"dinamik_ozet.{var}.kayip_recall_ort/std", std=r6(oz["kayip_recall_std"]), n=5, durum="terk", paradigma="Z2-esitlik-hatasi",
            terk_gerekcesi="scripts/hata_analizi.py MRR esitliginde ILK argmax'i aldi; RecBole >= ile SON en iyiyi secer (tahlil-tur2 sari bayrak #8). Yerine: " + base + ".mrr_secim_bedeli_recall.ort")
        rec(base + ".recall_mrr_seciminde.ort.eski", "recall@10_mrr_seciminde", MODEL_AD[var], r6(oz["recall_mrr_seciminde_ort"]), "",
            f"DWS/sonuclar/{eski_ozet}", f"dinamik_ozet.{var}.recall_mrr_seciminde_ort", durum="terk", paradigma="Z2-esitlik-hatasi",
            terk_gerekcesi="ayni hata; yerine " + base + ".recall_mrr_seciminde.ort")
        rec(base + ".mrr_secim_bedeli_ndcg.ort.eski", "mrr_secim_bedeli_ndcg@10", MODEL_AD[var], r6(oz["kayip_ndcg_ort"]), "",
            f"DWS/sonuclar/{eski_ozet}", f"dinamik_ozet.{var}.kayip_ndcg_ort", durum="terk", paradigma="Z2-esitlik-hatasi",
            terk_gerekcesi="ayni hata; yerine " + base + ".mrr_secim_bedeli_ndcg.ort")
        rec(base + ".recall_tepe_gecikmesi.eski", "recall_tepe_epoch_eksi_mrr_tepe_epoch", MODEL_AD[var], oz["recall_tepe_minus_mrr_tepe_epoch"], "epoch",
            f"DWS/sonuclar/{eski_ozet}", f"dinamik_ozet.{var}.recall_tepe_minus_mrr_tepe_epoch", durum="terk", paradigma="Z2-esitlik-hatasi",
            terk_gerekcesi="ayni hata; yerine " + base + ".recall_tepe_gecikmesi")
        for z, s in zip(zs, SEEDS):
            if abs(z["kayip"] - z["kayip_eski"]) > 1e-9:
                ln, row = csv_satir(DWS / eski_csv.replace("DWS/", ""), lambda r: r["varyant"] == var and r["seed"] == str(s))
                rec(f"{base}.mrr_secim_bedeli_recall.s{s}.eski", "mrr_secim_bedeli_recall@10", MODEL_AD[var], r6(row["kayip_recall"]), "", eski_csv,
                    f"satir {ln}, sutun kayip_recall (mrr_tepe_epoch {row['mrr_tepe_epoch']} != best_epoch_metrics {row['best_epoch_metrics']})",
                    seed=s, durum="terk", paradigma="Z2-esitlik-hatasi", terk_gerekcesi="ilk argmax hatasi; yerine " + f"{base}.mrr_secim_bedeli_recall.s{s}")
                rec(f"{base}.recall_mrr_seciminde.s{s}.eski", "recall@10_mrr_seciminde", MODEL_AD[var], r6(row["recall_mrr_seciminde"]), "", eski_csv,
                    f"satir {ln}, sutun recall_mrr_seciminde", seed=s, durum="terk", paradigma="Z2-esitlik-hatasi",
                    terk_gerekcesi=f"ilk argmax hatasi; RecBole secimi metrics.json valid_recall@10 = {z['recall_secilen']}")
# Tur 2 kart CSV'sindeki oracle sütunu düzeltilmiş mantıkla aynı mı?
z_t1 = {var: zs for onek, var, zs in z2_tablo if onek == "Z.t1"}
for cvar, (hip, evar, rows) in T2.items():
    for (_, r), s in zip(rows, SEEDS):
        zz = [z2_kosum(r["run_ebeveyn"])][0]
        assert abs(zz["kayip"] - float(r["oracle_bedel_ebeveyn"])) < 1e-6, (cvar, s, zz["kayip"], r["oracle_bedel_ebeveyn"])

# ---------------------------------------------------------------- (g) LightGCN teşhis eğrileri (damgasız)
TESHIS = {2020: "20261010-010843_lightgcn-teshis-uzun_s2020", 2021: "20261010-010843_lightgcn-teshis-uzun_s2021"}
T_NOT = ("DAMGASIZ koşum (.done yok; ~218. epochta bellek baskisiyla olduruldu). Leaderboard/sonuc DEGIL; yalniz teshis kaniti. "
         "Tek degisiklik stopping_step=300 (LightGCN varsayilan, valid_metric MRR@10).")
for s, run in TESHIS.items():
    assert not (DWS / "runs" / run / ".done").exists()
    P = prog(run); src = rel(DWS / "runs" / run / "progress.jsonl")
    kw = dict(seed=s, run_ids=[run], kanit_turu="teshis", damga="yok", leaderboard=False, eksen="teshis (H03)", not_=T_NOT)
    rec(f"T.lightgcn.s{s}.epoch_sayisi", "kaydedilen_epoch_sayisi", "LightGCN (teshis, sabir 300)", len(P), "epoch", src, f"satir sayisi {len(P)}", **kw)
    for ep in [14, 25, 50, 100, 150, 200]:
        row = P[ep]; assert row["epoch"] == ep
        rec(f"T.lightgcn.s{s}.recall@10.ep{ep}", "valid_recall@10", "LightGCN (teshis, sabir 300)", row["valid_recall@10"], "", src, f"satir {ep + 1} (epoch {ep})", epoch=ep, **kw)
    rec(f"T.lightgcn.s{s}.recall@10.son", "valid_recall@10", "LightGCN (teshis, sabir 300)", P[-1]["valid_recall@10"], "", src, f"satir {len(P)} (epoch {P[-1]['epoch']})", epoch=P[-1]["epoch"], **kw)
    rcv = np.array([r["valid_recall@10"] for r in P]); it = int(rcv.argmax())
    rec(f"T.lightgcn.s{s}.recall@10.tepe", "valid_recall@10_tepe", "LightGCN (teshis, sabir 300)", float(rcv.max()), "", src, f"satir {it + 1} (epoch {P[it]['epoch']})", epoch=P[it]["epoch"], **kw)
    # varsayılan koşumla yörünge özdeşliği (durma noktasına kadar)
    vrun = T1_BEKLENEN["lightgcn-varsayilan"][SEEDS.index(s)]
    Q = prog(vrun)
    dif = max(abs(a["valid_recall@10"] - b["valid_recall@10"]) + abs(a["loss"] - b["loss"]) for a, b in zip(Q, P))
    rec(f"T.lightgcn.s{s}.yorunge_ozdeslik_maxfark", "max(|dR@10|+|dloss|)_ortak_epochlar", "LightGCN varsayilan vs teshis", sig(dif, 3), "",
        src + ";" + rel(DWS / "runs" / vrun / "progress.jsonl"), f"ortak {len(Q)} epoch", **kw)
    for anahtar, sabir in [("valid_mrr@10", 10), ("valid_recall@10", 10), ("valid_mrr@10", 25), ("valid_recall@10", 25)]:
        sel, stop = recbole_oynat(P, anahtar, sabir)
        ad = anahtar.replace("valid_", "").replace("@10", "")
        rec(f"T.lightgcn.s{s}.oynatma.{ad}.sabir{sabir}.secilen_epoch", "oynatma_secilen_epoch", "LightGCN (RecBole early_stopping oynatmasi)", P[sel]["epoch"], "epoch", src,
            f"recbole_oynat(anahtar={anahtar}, sabir={sabir})", durma_epoch=(P[stop]["epoch"] if stop is not None else None),
            kesik_egri=(stop is None), **kw)
        rec(f"T.lightgcn.s{s}.oynatma.{ad}.sabir{sabir}.recall@10", "valid_recall@10_oynatma_secimi", "LightGCN (RecBole early_stopping oynatmasi)", P[sel]["valid_recall@10"], "", src,
            f"satir {sel + 1}", alt_sinir=(stop is None), **kw)
        if anahtar == "valid_mrr@10" and sabir == 10:
            dn = done(vrun)["metrics"]
            assert P[sel]["epoch"] == dn["best_epoch"] and P[stop]["epoch"] == dn["epoch_sayisi"] - 1, (s, P[sel]["epoch"], dn["best_epoch"])

# ================================================================ (i) Faz 2 ikinci geçiş: Tur 2 ekleri, Tur 3 (H07–H09), Tur 4a sabır, H10 hazırlığı
# Seçim kuralı (şef, 2026-10-11): DWS/runs/<run>/.done rc=0 + metrics.json; duman (override epochs<=3 ya da ItemKNN dışı
# epoch_sayisi<=3) hariç; aynı (varyant, seed) için birden çok geçerli koşum varsa EN YENİ alınır ve diğerleriyle bit-bit
# aynılığı assert edilir. NOT: ItemKNN yapı gereği tek epoch'tur (epoch_sayisi=1) -> 'epoch_sayisi<=3' kuralı ItemKNN'e uygulanmaz.
DET_ALAN = METR + ["best_epoch", "epoch_sayisi"]
ELENEN = {}
DET_TEKRAR = {}


def duman_mi(mt):
    try:
        ov = json.loads(mt.get("override") or "{}")
    except Exception:
        ov = {}
    if "epochs" in ov and int(ov["epochs"]) <= 3:
        return True
    return mt.get("model") != "ItemKNN" and int(mt.get("epoch_sayisi", 0)) <= 3


ESKI_KESIM = "20261012-000000"  # K6 (2026-10-13): Tur 5 öncesi bölümler (i)–(j) yalnız bu andan ÖNCEKİ koşumları görür
#   -> eski kayıtlar Tur 5 kuyruklarının (tur5, tur5-mv: bpr-ayarli / bpr-varsayilan çapraz referansları) eklenmesiyle DEĞİŞMEZ.
#   Tur 5 çapraz referanslarının bit-bit eşleşmesi tur5_ekler.py'de ayrıca assert edilir ve kaydedilir (S5.det.*).


def en_yeni_kosum(var, seed, kesim=ESKI_KESIM):
    """(secilen_run | None, [bit-bit ayni eski gecerli kosumlar])"""
    gecerli = []
    for a in sorted(glob.glob(str(DWS / "runs" / f"*_{var}_s{seed}"))):
        d = Path(a)
        if not d.is_dir() or d.name.split("_", 1)[1] != f"{var}_s{seed}":
            continue
        if kesim and d.name[:15] > kesim:
            continue
        try:
            dn = json.loads((d / ".done").read_text(encoding="utf-8"))
        except Exception:
            ELENEN[d.name] = "damgasiz (.done yok)"; continue
        if int(dn.get("rc", 1)) != 0 or not (d / "metrics.json").exists():
            ELENEN[d.name] = f"rc={dn.get('rc')} / metrics.json={'var' if (d / 'metrics.json').exists() else 'yok'}"; continue
        if duman_mi(dn["metrics"]):
            ELENEN[d.name] = "duman (epochs<=3)"; continue
        gecerli.append((d.name, dn["metrics"]))
    if not gecerli:
        return None, []
    sec, ref = gecerli[-1]
    for ad, mt in gecerli[:-1]:
        fark = max(abs(float(mt[k]) - float(ref[k])) for k in DET_ALAN)
        assert fark == 0, f"{var} s{seed}: {ad} ile {sec} bit-bit ayni degil (max fark {fark})"
    if len(gecerli) > 1:
        DET_TEKRAR[(var, seed)] = [ad for ad, _ in gecerli]
    return sec, [ad for ad, _ in gecerli[:-1]]


def mget(run, m):
    mt = done(run)["metrics"]
    if m.startswith("alt_grup."):
        return float(mt["alt_grup"][m.split(".", 1)[1]])
    return float(mt[m])


def alt_grup_kaydet(onek, var, runs, eksen):
    vals = {}
    for s, run in zip(SEEDS, runs):
        ag = done(run)["metrics"].get("alt_grup")
        if not ag:
            continue
        for k, v in ag.items():
            vals.setdefault(k, []).append(v)
            rec(f"{onek}.{KISA[var]}.altgrup.{k}.s{s}", f"alt_grup:{k}", MODEL_AD[var], v, "etkilesim" if "esik" in k else "",
                rel(DWS / "runs" / run / ".done"), f"metrics.alt_grup.{k}", seed=s, run_ids=[run], eksen=eksen,
                tanim="kullanicilar egitim etkilesim sayisina (n_train) gore aktivite_esik1_n_train / aktivite_esik2_n_train esikleriyle dusuk/orta/yuksek gruplara ayrilir (rakip_kos.py)")
    for k, lst in vals.items():
        if len(lst) == 5:
            a = np.array(lst, float)
            rec(f"{onek}.{KISA[var]}.altgrup.{k}.ort", f"alt_grup:{k}", MODEL_AD[var], r6(a.mean()), "etkilesim" if "esik" in k else "",
                ";".join(rel(DWS / "runs" / r / ".done") for r in runs), f"metrics.alt_grup.{k}, n=5 seed ortalamasi", std=r6(a.std(ddof=1)), n=5,
                run_ids=list(runs), eksen=eksen, hesap="ort, std(ddof=1)")
    return vals


def esles_kaydet(base, ad, cocuk, ref, eksen, metrikler=None, uyari=None, not_=None):
    """cocuk - referans, ayni seed (eslestirilmis). Kaynak: .done metrics. Doner {m: (ort, p, d)}"""
    metrikler = metrikler or METR
    src = ";".join(rel(DWS / "runs" / r / ".done") for r in list(cocuk) + list(ref))
    out = {}
    for m in metrikler:
        c = np.array([mget(r, m) for r in cocuk]); e = np.array([mget(r, m) for r in ref])
        d = np.round(c - e, 6)  # kaynak 4 (alt_grup 6) hane; float gürültüsü atılır
        kisa_m = m.replace("valid_", "").replace("alt_grup.", "altgrup.")
        npoz, nsif, nneg = int((d > 0).sum()), int((d == 0).sum()), int((d < 0).sum())
        p = None if np.all(d == d[0]) else float(stats.ttest_rel(c, e).pvalue)
        rec(f"{base}.{kisa_m}.fark", f"esl_fark_{kisa_m}", ad, r6(d.mean()), "", src, f"metrics.{m}: cocuk - referans, ayni seed (seed 2020..2024)",
            std=r6(d.std(ddof=1)), n=5, std_anlami="sd_fark", pozitif_seed=npoz, sifir_seed=nsif, negatif_seed=nneg,
            run_ids=list(cocuk) + list(ref), eksen=eksen, uyari=uyari if m == "valid_recall@10" else None, not_=not_ if m == "valid_recall@10" else None)
        rec(f"{base}.{kisa_m}.p_t", f"esl_t_p_{kisa_m}", ad, None if p is None else sig(p), "", src, f"metrics.{m}, cocuk vs referans",
            n=5, hesap="scipy.stats.ttest_rel (iki yonlu), seed duzeyi", eksen=eksen,
            aciklama=("tum farklar ayni -> t tanimsiz" if p is None else None))
        if m == "valid_recall@10":
            for s, rc_, rr, dd in zip(SEEDS, cocuk, ref, d):
                rec(f"{base}.{kisa_m}.fark.s{s}", f"esl_fark_{kisa_m}", ad, r6(dd), "", rel(DWS / "runs" / rc_ / ".done") + ";" + rel(DWS / "runs" / rr / ".done"),
                    f"metrics.{m}: cocuk - referans", seed=s, run_ids=[rc_, rr], eksen=eksen)
            rec(f"{base}.{kisa_m}.pozitif_seed_sayisi", "fark_pozitif_seed_sayisi", ad, npoz, "seed", src, f"metrics.{m}; d>0 sayisi (d=0: {nsif}, d<0: {nneg})",
                n=5, eksen=eksen)
            if (d != 0).any():
                w = stats.wilcoxon(c, e)
                rec(f"{base}.{kisa_m}.p_wilcoxon", f"wilcoxon_p_{kisa_m}", ad, sig(w.pvalue), "", src, f"metrics.{m}", n=5, n_sifir_disi=int((d != 0).sum()),
                    hesap="scipy.stats.wilcoxon (iki yonlu; zero_method='wilcox' sifir farklari atar)", eksen=eksen,
                    not_="n=5'te ulasilabilecek en kucuk p 0.0625; sifir farklar atildiginda daha da buyur")
        out[m] = (float(d.mean()), p, d)
    return out


def kart_capraz(kart_path, cvar, cocuk_runs):
    """DWS kart CSV'si (tur_eslesmis.py) ile .done'dan hesaplanan farklar ayni mi; ebeveyn run listesini döndürür."""
    rows = sorted([(i + 2, r) for i, r in enumerate(csv.DictReader(open(kart_path, encoding="utf-8"))) if r["kart_cocuk"] == cvar],
                  key=lambda x: int(x[1]["seed"]))
    assert [int(r["seed"]) for _, r in rows] == SEEDS, cvar
    assert [r["run_cocuk"] for _, r in rows] == list(cocuk_runs), (cvar, [r["run_cocuk"] for _, r in rows], cocuk_runs)
    for _, r in rows:
        for m in METR:
            dd = mget(r["run_cocuk"], m) - mget(r["run_ebeveyn"], m)
            assert abs(dd - float(r["d_" + m])) < 2e-6, (cvar, r["seed"], m)
    return rows


# ---------------------------------------------------------------- (i.1) Tur 2 ekleri: alt_grup, deterministik tekrarlar, ItemKNN-r10 referans kolu
for cvar, (hip, evar, rows) in T2.items():
    alt_grup_kaydet("S", cvar, [r["run_cocuk"] for _, r in rows], f"secim metrigi kolu (Tur 2, {hip})")
R10 = {}
for var in ["bpr-varsayilan-r10", "neumf-varsayilan-r10", "lightgcn-varsayilan-r10", "itemknn-varsayilan-r10"]:
    R10[var] = [en_yeni_kosum(var, s)[0] for s in SEEDS]
    assert all(R10[var]), var
    if var in T2:  # S.* kayıtları tur2 koşumlarından; en yeni (tur3 tekrarı) ile değerler aynı olmalı
        for (_, r), run in zip(T2[var][2], R10[var]):
            assert all(mget(run, m) == mget(r["run_cocuk"], m) for m in DET_ALAN), (var, run)
# ItemKNN-r10 (tur3 referans kolu): yapı gereği itemknn-varsayilan (Tur 1) ile özdeş olmalı
seed_kayitlari("S", "itemknn-varsayilan-r10", R10["itemknn-varsayilan-r10"], "referans kol (Tur 3, H08)", "kuyruk tur3 (referans kol)")
it_fark = max(abs(mget(a, m) - mget(b, m)) for a, b in zip(R10["itemknn-varsayilan-r10"], T1_BEKLENEN["itemknn-varsayilan"]) for m in METR)
rec("S.det.itemknn_r10_vs_itemknn.maxfark", "max_mutlak_fark_4_metrik", "ItemKNN (secim R@10) vs ItemKNN (secim MRR)", sig(it_fark, 3) if it_fark else 0.0, "",
    ";".join(rel(DWS / "runs" / r / ".done") for r in R10["itemknn-varsayilan-r10"] + T1_BEKLENEN["itemknn-varsayilan"]), "metrics.valid_{recall,ndcg,mrr,hit}@10, 5 seed",
    run_ids=R10["itemknn-varsayilan-r10"] + T1_BEKLENEN["itemknn-varsayilan"], eksen="referans kol (Tur 3, H08)",
    uyari=(None if it_fark == 0 else "ItemKNN tek epoch: secim metrigi sonucu degistirmemeliydi; fark sayisal yeniden hesap/rastgelelikten olabilir, kart ebeveyni itemknn-varsayilan (Tur 1)"))
# (deterministik tekrar kayıtları S.det.*.tekrar.s* -> §i.6c'de, tüm en_yeni_kosum çağrılarından SONRA yazılır)

# ---------------------------------------------------------------- (i.2) arama koşumları: seçilen hiperparametreler (en_iyi.json)
ARAMA = {}


def arama_kaydet(mod, model_ad):
    adaylar = []
    for a in sorted(glob.glob(str(DWS / "runs" / f"*_arama-{mod}_s2019"))):
        d = Path(a)
        if d.name.split("_", 1)[1] != f"arama-{mod}_s2019":
            continue
        try:
            dn = json.loads((d / ".done").read_text(encoding="utf-8"))
        except Exception:
            ELENEN[d.name] = "damgasiz (.done yok; arama suruyor olabilir)"; continue
        if int(dn.get("rc", 1)) == 0 and (d / "en_iyi.json").exists():
            adaylar.append(d.name)
        else:
            ELENEN[d.name] = f"rc={dn.get('rc')}"
    if not adaylar:
        return None
    run = adaylar[-1]
    p = DWS / "runs" / run / "en_iyi.json"
    ej = json.loads(p.read_text(encoding="utf-8"))
    assert ej["arama_run_id"] == run and not ej["duman"], run
    src = rel(p)
    kw = dict(run_ids=[run], eksen="ayarli eksen arama (seed 2019 bolmesi)", veri_seti="ml-100k (seed-2019 bolmesi)")
    uzay = {u["ad"]: f"{u['tur']}({u['deger']})" for u in ej["uzay_tanimi"]}
    for hp, v in ej["parametreler"].items():
        rec(f"AR.{mod}.secilen.{hp}", f"secilen_hp:{hp}", model_ad, v, "", src, f"parametreler.{hp}",
            varsayilan=ej["varsayilan_parametreler"].get(hp), arama_uzayi=uzay.get(hp),
            varsayilandan_farkli=(v != ej["varsayilan_parametreler"].get(hp)) if hp in ej["varsayilan_parametreler"] else None, **kw)
    # epoch tavanına ulaşan denemeler (sabır tetiklenmeden tavanda bitenler). arama_kos.py 'kesik' tanımı daha dar:
    # epoch_sayisi == tavan VE best_epoch >= tavan-10. Tavanda biten ama kesik sayılmayan denemeler sağdan sansürlüdür.
    if ej["model"] != "ItemKNN":
        tav = [x for x in ej["deneme_listesi"] if x.get("epoch_sayisi") == ej["epoch_tavani"]]
        rec(f"AR.{mod}.tavana_ulasan_deneme", "epoch_tavaninda_biten_deneme_sayisi", model_ad, len(tav), "deneme", src,
            f"deneme_listesi[epoch_sayisi == epoch_tavani ({ej['epoch_tavani']})]", deneme_no=[x["deneme_no"] for x in tav],
            best_epoch=[x["best_epoch"] for x in tav], valid_recall_s2019=[x["valid_recall@10"] for x in tav],
            kesik_sayilan=sum(bool(x.get("kesik")) for x in tav),
            tanim="arama_kos.py:323 kesik = epoch_sayisi==tavan ve best_epoch>=tavan-10; burada yalniz epoch_sayisi==tavan sayilir",
            uyari=(None if not tav else f"{len(tav)} deneme sabir tetiklenmeden {ej['epoch_tavani']} epoch tavaninda bitti (saga sansurlu; "
                                         f"{sum(not x.get('kesik') for x in tav)} tanesi 'kesik' kuralina girmedi); bu denemelerin skoru alt sinirdir"), **kw)
    for k, b in [("s2019_valid_recall@10", ""), ("gerceklesen_deneme", "deneme"), ("max_evals", "deneme"), ("benzersiz_konfig", "konfig"),
                 ("kesik_deneme", "deneme"), ("basarisiz_deneme", "deneme"), ("en_iyi_deneme_no", ""), ("arama_sure_sn", "s"),
                 ("epoch_tavani", "epoch"), ("varsayilan_ile_ayni", "")]:
        rec(f"AR.{mod}.{k}", k, model_ad, ej[k], b, src, k, **kw,
            aciklama=("seed-2019 bolmesinin DOGRULAMA kumesinde (5 degerlendirme tohumundan ayri)" if k.startswith("s2019") else None))
    eb = next(x for x in ej["deneme_listesi"] if x["deneme_no"] == ej["en_iyi_deneme_no"])
    for k in ["best_epoch", "epoch_sayisi", "kesik"]:
        rec(f"AR.{mod}.en_iyi_deneme.{k}", f"en_iyi_deneme_{k}", model_ad, eb[k], "epoch" if k != "kesik" else "", src,
            f"deneme_listesi[deneme_no={ej['en_iyi_deneme_no']}].{k}", **kw)
    rec(f"AR.{mod}.protokol", "arama_protokolu", model_ad, f"TPE, n_startup {ej['n_startup_jobs']}, {ej['rstate']}, sabit {json.dumps(ej['sabit_override'])}", "",
        src, "n_startup_jobs, rstate, sabit_override", protokol_sha256=ej["protokol_sha256"], uzay_sha256=ej["uzay_sha256"], **kw)
    ARAMA[mod] = (run, ej, hashlib.sha256(p.read_bytes()).hexdigest()[:16])
    return run


def ayarli_baglanti_dogrula(mod, runs):
    """Doğrulama koşumları gerçekten bu aramanın en_iyi.json'unu mu kullandı (sha + override)?"""
    run, ej, sha = ARAMA[mod]
    for r in runs:
        mt = done(r)["metrics"]; ov = json.loads(mt["override"])
        assert mt["arama_run_id"] == run and mt["params_sha256"] == sha and int(mt["arama_deneme_sayisi"]) == 20 and int(mt["arama_seed"]) == 2019, r
        assert all(ov[k] == v for k, v in ej["parametreler"].items()), r
        assert ov.get("valid_metric") == "Recall@10" and int(ov.get("stopping_step")) == 25, r


for mod, ad in [("bpr", "BPR"), ("itemknn", "ItemKNN"), ("neumf", "NeuMF"), ("lightgcn", "LightGCN")]:
    arama_kaydet(mod, ad)
assert all(m in ARAMA for m in ["bpr", "itemknn", "neumf"])

# ---------------------------------------------------------------- (i.3) Tur 3 ayarlı eksen (H07–H09)
KART3 = DWS / "results" / "tur3-eslesmis-kart.csv"
OZ3 = json.loads((DWS / "results" / "tur3-eslesmis-ozet.json").read_text(encoding="utf-8"))
T3 = {}
H09_UYARI = ("Beklenti ihlali (H09 on-kayitli aralik [+0.005, +0.045]; olculen ~0; katalog: 'ayarlanmis yapilandirma ayarlanmamistan iyi degil'). "
             "Ariza dislandi (tahlil-tur3 §4: hp RecBole config'ine ulasti, kopru/split tutarli, sha eslesti); secilen konfig varsayilandan yalniz lr'de farkli "
             "(0.000918 vs 0.001). Bulgu olarak 'ayar ~ varsayilan' cercevesinde raporlanir.")
TEKRAR_ESLEME = {}  # cvar -> [(seed, kart kosumu, en yeni bit-bit ayni tekrar)]
for cvar, hip, mod in [("bpr-ayarli", "H07", "bpr"), ("itemknn-ayarli", "H08", "itemknn"), ("neumf-ayarli", "H09", "neumf")]:
    runs = [en_yeni_kosum(cvar, s)[0] for s in SEEDS]
    assert all(runs), cvar
    # Kart CSV'si (tur3) Tur 3 koşumlarını listeler. Tur 4 kuyruğu bpr-ayarli'yi çapraz referans olarak yeniden koştu;
    # en yeni koşum bit-bit aynı tekrar ise (en_yeni_kosum assert'i) kayıtlar KART koşumundan alınır (id/kaynak kararlı kalır).
    _kart = {int(r["seed"]): r["run_cocuk"] for r in csv.DictReader(open(KART3, encoding="utf-8")) if r["kart_cocuk"] == cvar}
    for i, s in enumerate(SEEDS):
        if runs[i] != _kart[s]:
            assert _kart[s] in DET_TEKRAR.get((cvar, s), []), (cvar, s, runs[i], _kart[s])
            TEKRAR_ESLEME.setdefault(cvar, []).append((s, _kart[s], runs[i]))
            runs[i] = _kart[s]
    ayarli_baglanti_dogrula(mod, runs)
    seed_kayitlari("A", cvar, runs, f"ayarli eksen (Tur 3, {hip})", "kuyruk tur3", uyari=H09_UYARI if hip == "H09" else None)
    alt_grup_kaydet("A", cvar, runs, f"ayarli eksen (Tur 3, {hip})")
    rows = kart_capraz(KART3, cvar, runs)
    eb_runs = [r["run_ebeveyn"] for _, r in rows]
    evar = rows[0][1]["ebeveyn"]
    res = esles_kaydet(f"A.esl.{KISA[cvar]}_eksi_kart_ebeveyn", f"{MODEL_AD[cvar]} - {evar} (kart ebeveyni)", runs, eb_runs, f"Tur 3 {hip} (kart)",
                       uyari=H09_UYARI if hip == "H09" else None,
                       not_=("Iki degisken: hp + sabir 10->25 (protokol v2). Ayristirma: A.esl.*_eksi_s25 (Delta_hp) ve P.esl.*_eksi_r10 (Delta_sabir)"
                             if hip != "H08" else "ItemKNN tek epoch: sabir etkisiz; Delta = Delta_hp"))
    oz = OZ3[cvar]["d_valid_recall@10"]
    assert abs(oz["ort"] - res["valid_recall@10"][0]) < 1e-4 and abs(oz["p_t"] - res["valid_recall@10"][1]) < 1e-3, (cvar, oz, res["valid_recall@10"][:2])
    # popülerlik / Q1 farkları (kart CSV sütunlarından; seed başına per-user kırılım DWS'te hesaplandı)
    lns = ",".join(str(ln) for ln, _ in rows)
    for col, m in [("oneri:coverage@10", "coverage@10"), ("oneri:head20_payi", "head20_payi"), ("kuyruk80:valid_isabet_orani", "kuyruk80_isabet"),
                   ("head20:valid_isabet_orani", "head20_isabet"), ("Q1_seyrek:hit@10", "Q1_hit@10"), ("Q1_seyrek:recall@10", "Q1_recall@10"),
                   ("Q4_yogun:recall@10", "Q4_recall@10")]:
        c = np.array([float(r[col + "_c"]) for _, r in rows]); e = np.array([float(r[col + "_e"]) for _, r in rows])
        d = np.array([float(r["d_" + col]) for _, r in rows]); assert np.allclose(d, c - e, atol=2e-6), (cvar, col)
        base = f"A.esl.{KISA[cvar]}_eksi_kart_ebeveyn.{m}"
        rec(base + ".fark", f"esl_fark_{m}", f"{MODEL_AD[cvar]} - {evar}", r6(d.mean()), "", rel(KART3), f"satirlar {lns}, sutun d_{col}",
            std=r6(d.std(ddof=1)), n=5, std_anlami="sd_fark", run_ids=runs + eb_runs, eksen=f"Tur 3 {hip} (kart)")
        rec(base + ".p_t", f"esl_t_p_{m}", f"{MODEL_AD[cvar]} - {evar}", sig(stats.ttest_rel(c, e).pvalue), "", rel(KART3), f"satirlar {lns}, sutun {col}_c/{col}_e",
            n=5, hesap="scipy.stats.ttest_rel (iki yonlu)", eksen=f"Tur 3 {hip} (kart)")
    T3[cvar] = (hip, runs, eb_runs, evar)
kirilim_kaydet("A.kir", DWS / "results" / "tur3-kirilim.csv", ["bpr-ayarli", "itemknn-ayarli", "neumf-ayarli", "bpr-varsayilan-r10", "neumf-varsayilan-r10"],
               T1_SEC, "ayarli eksen (Tur 3)")

# ---------------------------------------------------------------- (i.4) Tur 4a sabır ablasyonu: <model>-varsayilan-r10 -> -r10-s25 (tek değişken stopping_step 10->25)
BEK4 = json.loads((DWS / "preregistration" / "queues" / "tur4-sabir.beklenti.json").read_text(encoding="utf-8"))
BEK4_AR = {k["varyant"]: k for k in BEK4["asama"]["3"]["kurallar"] if k["tur"] == "aralik" and "varyant" in k}
P4 = {}
for mod in ["bpr", "neumf", "lightgcn"]:
    v10, v25 = f"{mod}-varsayilan-r10", f"{mod}-varsayilan-r10-s25"
    r25 = [en_yeni_kosum(v25, s)[0] for s in SEEDS]
    assert all(r25), v25
    r10 = R10[v10]
    for a, b in zip(r10, r25):
        o10, o25 = json.loads(done(a)["metrics"]["override"]), json.loads(done(b)["metrics"]["override"])
        assert o10 == {"valid_metric": "Recall@10"} and o25 == {"valid_metric": "Recall@10", "stopping_step": 25}, (a, b)  # tek değişken
    eks = "sabir ablasyonu (Tur 4a)"
    vals = seed_kayitlari("P", v25, r25, eks, "kuyruk tur4-sabir / tur4-sabir-devam / tur4-sabir-devam2 (damgasiz kesilen kosumlar elendi)")
    alt_grup_kaydet("P", v25, r25, eks)
    ag_m = [f"alt_grup.valid_recall@10_aktivite_{g}" for g in ("dusuk", "orta", "yuksek")]
    res = esles_kaydet(f"P.esl.{KISA[v25]}_eksi_r10", f"{MODEL_AD[v25]} - {MODEL_AD[v10]}", r25, r10, eks, metrikler=METR + ag_m,
                       not_="r10 referansi: S.* kayitlari (tur2 kosumlari) ile bit-bit ayni en yeni rc=0 kosum")
    P4[mod] = (r10, r25, res)
    # yörünge önek özdeşliği: sabır 25 koşumu, r10 koşumunun durduğu yere kadar aynı yörüngeyi izlemeli (kollar yalnız sabırda farklı)
    difs, ldifs, nfark = [], [], []
    for a, b in zip(r10, r25):
        A, B = prog(a), prog(b)
        assert len(B) >= len(A) and all(x["epoch"] == y["epoch"] for x, y in zip(A, B))
        difs.append(max(abs(x[k] - y[k]) for x, y in zip(A, B) for k in ("loss", "valid_recall@10", "valid_mrr@10")))
        ldifs.append(max(abs(x["loss"] - y["loss"]) for x, y in zip(A, B)))
        nfark.append(sum(any(x[k] != y[k] for k in ("valid_recall@10", "valid_mrr@10", "valid_ndcg@10")) for x, y in zip(A, B)))
        assert int(done(a)["metrics"]["best_epoch"]) <= int(done(b)["metrics"]["best_epoch"])  # sabır 25 seçimi r10 seçiminden önce olamaz
    s3 = lambda x: sig(x, 3) if x else 0.0
    rec(f"P.{KISA[v25]}.yorunge_onek_maxfark", "max(|dloss|,|dR@10|,|dMRR@10|)_r10_epochlari", f"{MODEL_AD[v25]} vs {MODEL_AD[v10]}", s3(max(difs)), "",
        ";".join(rel(DWS / "runs" / r / "progress.jsonl") for r in r10 + r25), "ortak epochlar (r10 kosumunun tum epochlari)", seed_basina=[s3(x) for x in difs],
        loss_maxfark_seed_basina=[s3(x) for x in ldifs], metrik_farkli_epoch_sayisi_seed_basina=nfark, run_ids=r10 + r25, eksen=eks,
        aciklama="valid metrikleri 4 haneye yuvarli kaydedilir; 1e-4 duzeyindeki fark tek bir yuvarlama basamagi kaymasidir (CPU kayan nokta)")
    # en iyi epoch dağılımı ve durma nedeni (sabır mı tavan mı)
    for var, runs, sabir in [(v10, r10, 10), (v25, r25, 25)]:
        be = [int(done(r)["metrics"]["best_epoch"]) for r in runs]; ep = [int(done(r)["metrics"]["epoch_sayisi"]) for r in runs]
        srcs = ";".join(rel(DWS / "runs" / r / ".done") for r in runs)
        rec(f"P.{KISA[var]}.best_epoch.liste", "best_epoch_liste", MODEL_AD[var], be, "epoch", srcs, "metrics.best_epoch (seed 2020..2024)",
            min=min(be), max=max(be), medyan=float(np.median(be)), run_ids=list(runs), eksen=eks)
        rec(f"P.{KISA[var]}.sabirla_duran_seed", "sabir_kuraliyla_duran_seed_sayisi", MODEL_AD[var], int(sum(e_ - b_ == sabir + 2 for b_, e_ in zip(be, ep))), "seed",
            srcs, f"metrics.epoch_sayisi - metrics.best_epoch == sabir+2 ({sabir + 2})", tavanda_kesilen=int(sum(e_ >= 300 for e_ in ep)), n=5, run_ids=list(runs), eksen=eks,
            tanim="RecBole: en iyi epoch'tan sonra sabir+1 iyilesmeyen epoch -> dur; epoch_sayisi = best_epoch + sabir + 2; tavan epochs=300")
    # ön-kayıtlı aralık (kuyruk/tur4-sabir.beklenti.json aşama 3)
    k = BEK4_AR[v25]
    ic = int(sum(k["alt"] <= v <= k["ust"] for v in vals["valid_recall@10"]))
    rec(f"P.beklenti.{KISA[v25]}.aralik_ici_seed", "on_kayitli_aralik_ici_seed_sayisi", MODEL_AD[v25], ic, "seed", "DWS/kuyruk/tur4-sabir.beklenti.json",
        f"asama.3.kurallar[varyant={v25}] alt={k['alt']} ust={k['ust']}", n=5, kaynak_gerekce=k["kaynak"], eksen=eks,
        uyari=(None if ic == 5 else "on-kayitli aralik disinda seed var (beklenti-ihlali.md)"))
# H10 riski: arama protokolü v2 epoch tavanı (AR.*.epoch_tavani; aynı protokol sha) LightGCN'in sabır-25 en iyi epoch'larının altında mı?
_tav = {ARAMA[m][1]["protokol_sha256"]: ARAMA[m][1]["epoch_tavani"] for m in ARAMA}
assert len(_tav) == 1
_tavan = list(_tav.values())[0]
_be = [int(done(r)["metrics"]["best_epoch"]) for r in P4["lightgcn"][1]]
rec("P.lightgcn_s25.best_epoch_ge_arama_tavani", "best_epoch_arama_epoch_tavanina_esit_veya_buyuk_seed_sayisi", MODEL_AD["lightgcn-varsayilan-r10-s25"],
    int(sum(b >= _tavan for b in _be)), "seed", ";".join(rel(DWS / "runs" / r / ".done") for r in P4["lightgcn"][1]) + ";" + rel(DWS / "runs" / ARAMA["bpr"][0] / "en_iyi.json"),
    f"metrics.best_epoch (5 seed) vs en_iyi.json epoch_tavani={_tavan} (protokol_sha256 {list(_tav)[0]})", n=5, epoch_tavani=_tavan, eksen="sabir ablasyonu (Tur 4a) -> H10 riski",
    uyari=("H10 arama denemeleri epoch tavaniyla kesilebilir: varsayilan lr'de LightGCN sabir 25 ile en iyi epoch'a tavanin otesinde ulasiyor; "
           "arama dusuk lr'li konfigleri kesik degerlendirip yuksek lr'ye kayabilir (en_iyi.json kesik_deneme ve en_iyi_deneme.kesik izlenmeli)"))
# modeller arası (sabır 25 ekseninde, aynı seed)
for mod in ["lightgcn", "neumf"]:
    esles_kaydet(f"P.esl.{mod}_s25_eksi_bpr_s25", f"{MODEL_AD[mod + '-varsayilan-r10-s25']} - {MODEL_AD['bpr-varsayilan-r10-s25']}",
                 P4[mod][1], P4["bpr"][1], "sabir ablasyonu (Tur 4a), modeller arasi", metrikler=["valid_recall@10", "valid_ndcg@10"])

# ---------------------------------------------------------------- (i.5) ayrıştırma: Δ_toplam(ayarli - r10) = Δ_sabır(s25 - r10) + Δ_hp(ayarli - s25)
for cvar, mod in [("bpr-ayarli", "bpr"), ("neumf-ayarli", "neumf")]:
    hip, runs, eb_runs, evar = T3[cvar]
    v25 = f"{mod}-varsayilan-r10-s25"
    r10, r25, _ = P4[mod]
    res_hp = esles_kaydet(f"A.esl.{KISA[cvar]}_eksi_s25", f"{MODEL_AD[cvar]} - {MODEL_AD[v25]}", runs, r25, f"Tur 3/4a {hip} Delta_hp (tek degisken: hp)",
                          uyari=H09_UYARI if hip == "H09" else None)
    res_top = esles_kaydet(f"A.esl.{KISA[cvar]}_eksi_r10", f"{MODEL_AD[cvar]} - {MODEL_AD[mod + '-varsayilan-r10']}", runs, r10, f"Tur 3/4a {hip} Delta_toplam (hp + sabir)",
                           metrikler=["valid_recall@10", "valid_ndcg@10"])
    for m in ["valid_recall@10", "valid_ndcg@10"]:
        km = m.replace("valid_", "")
        dt, ds, dh = res_top[m][2], P4[mod][2][m][2], res_hp[m][2]
        assert np.allclose(dt, ds + dh, atol=1e-6), (cvar, m)
        rec(f"A.ayristirma.{KISA[cvar]}.{km}", f"ayristirma_{km}", MODEL_AD[cvar], r6(dt.mean()), "", "evidence.json (turetilmis)",
            f"A.esl.{KISA[cvar]}_eksi_r10.{km}.fark = P.esl.{KISA[v25]}_eksi_r10.{km}.fark + A.esl.{KISA[cvar]}_eksi_s25.{km}.fark",
            delta_sabir=r6(ds.mean()), delta_hp=r6(dh.mean()),
            kaynak_idler=[f"A.esl.{KISA[cvar]}_eksi_r10.{km}.fark", f"P.esl.{KISA[v25]}_eksi_r10.{km}.fark", f"A.esl.{KISA[cvar]}_eksi_s25.{km}.fark"],
            turetilmis="seed basina toplanabilir ozdeslik (assert)", eksen=f"Tur 3/4a {hip}")
# ItemKNN: tek epoch, sabır etkisiz -> Δ_hp = itemknn-ayarli - itemknn-varsayilan (kart) zaten A.esl.itemknn_ayarli_eksi_kart_ebeveyn

# ---------------------------------------------------------------- (i.6) H10: lightgcn-ayarli (Tur 4b) — 5/5 + en_iyi.json gelince otomatik
H10_RUNS = [en_yeni_kosum("lightgcn-ayarli", s)[0] for s in SEEDS]
H10_DURUM = f"lightgcn-ayarli gecerli kosum {sum(bool(r) for r in H10_RUNS)}/5; arama-lightgcn en_iyi.json {'VAR' if 'lightgcn' in ARAMA else 'YOK'}"
H10_MD = DWS / "preregistration" / "hypotheses" / "H10.md"
_h10 = H10_MD.read_text(encoding="utf-8").splitlines()
_h10_ln = next(i for i, l in enumerate(_h10) if l.startswith("| Beklenen etki"))
assert "[−0.003, +0.018]" in _h10[_h10_ln], "H10 on-kayitli aralik satiri degisti"
H10_ALT, H10_UST = -0.003, 0.018
if all(H10_RUNS) and "lightgcn" in ARAMA:
    ayarli_baglanti_dogrula("lightgcn", H10_RUNS)
    r10, r25, res_s = P4["lightgcn"]
    _d = np.round(np.array([mget(a, "valid_recall@10") for a in H10_RUNS]) - np.array([mget(b, "valid_recall@10") for b in r10]), 6)
    _ic = H10_ALT <= _d.mean() <= H10_UST
    _hp_fark = sorted(k for k, v in ARAMA["lightgcn"][1]["parametreler"].items() if v != ARAMA["lightgcn"][1]["varsayilan_parametreler"].get(k))
    H10_UYARI = (None if _ic else
                 f"Beklenti ihlali (H10 on-kayitli Delta R@10 (lightgcn-ayarli - lightgcn-varsayilan-r10) araligi [{H10_ALT:+.3f}, {H10_UST:+.3f}]; olculen "
                 f"{_d.mean():+.4f}; katalog: 'yon/buyukluk beklentinin disinda'). Mekanizma olculdu (A.ayristirma.lightgcn_ayarli.*): kazancin "
                 f"neredeyse tamami sabir 10->25'ten (P.esl.lightgcn_s25_eksi_r10), hp payi kucuk ve anlamsiz (A.esl.lightgcn_ayarli_eksi_s25). "
                 f"Kartin ongordugu mekanizma (n_layers 3, reg 1e-4) devrede DEGIL: secilen konfig varsayilandan yalniz {', '.join(_hp_fark)} ile ayrisiyor. "
                 f"M4 tavani (+0.050) asilmadi.")
    rec("A.beklenti.H10.aralik", "on_kayitli_beklenen_aralik_dR@10", "LightGCN (ayarli) - LightGCN (secim R@10)", [H10_ALT, H10_UST], "",
        rel(H10_MD), f"satir {_h10_ln + 1} ('Beklenen etki')", olculen=r6(_d.mean()), aralik_ici=bool(_ic), eksen="Tur 4b H10", uyari=H10_UYARI)
    seed_kayitlari("A", "lightgcn-ayarli", H10_RUNS, "ayarli eksen (Tur 4b, H10)", "kuyruk tur4 (H10)")
    alt_grup_kaydet("A", "lightgcn-ayarli", H10_RUNS, "ayarli eksen (Tur 4b, H10)")
    res_hp = esles_kaydet("A.esl.lightgcn_ayarli_eksi_s25", "LightGCN (ayarli) - LightGCN (R@10, sabir 25)", H10_RUNS, r25, "Tur 4b H10 Delta_hp (tek degisken: hp)",
                          not_="tek degisken: secilen hp (yalniz lr farkli); sabir ve secim olcutu ayni")
    res_top = esles_kaydet("A.esl.lightgcn_ayarli_eksi_r10", "LightGCN (ayarli) - LightGCN (secim R@10)", H10_RUNS, r10, "Tur 4b H10 Delta_toplam (hp + sabir; kart ebeveyni)",
                           metrikler=["valid_recall@10", "valid_ndcg@10"], uyari=H10_UYARI,
                           not_="Iki degisken: hp + sabir 10->25 (protokol v2). Ayristirma: A.esl.lightgcn_ayarli_eksi_s25 (Delta_hp) ve P.esl.lightgcn_s25_eksi_r10 (Delta_sabir)")
    for m in ["valid_recall@10", "valid_ndcg@10"]:
        km = m.replace("valid_", "")
        dt, ds, dh = res_top[m][2], res_s[m][2], res_hp[m][2]
        assert np.allclose(dt, ds + dh, atol=1e-6), ("lightgcn", m)
        rec(f"A.ayristirma.lightgcn_ayarli.{km}", f"ayristirma_{km}", "LightGCN (ayarli)", r6(dt.mean()), "", "evidence.json (turetilmis)",
            f"A.esl.lightgcn_ayarli_eksi_r10.{km}.fark = P.esl.lightgcn_s25_eksi_r10.{km}.fark + A.esl.lightgcn_ayarli_eksi_s25.{km}.fark",
            delta_sabir=r6(ds.mean()), delta_hp=r6(dh.mean()), sabir_payi=r6(ds.mean() / dt.mean()) if dt.mean() else None,
            kaynak_idler=[f"A.esl.lightgcn_ayarli_eksi_r10.{km}.fark", f"P.esl.lightgcn_s25_eksi_r10.{km}.fark", f"A.esl.lightgcn_ayarli_eksi_s25.{km}.fark"],
            turetilmis="seed basina toplanabilir ozdeslik (assert)", eksen="Tur 4b H10")
    be = [int(done(r)["metrics"]["best_epoch"]) for r in H10_RUNS]; ep = [int(done(r)["metrics"]["epoch_sayisi"]) for r in H10_RUNS]
    rec("A.lightgcn_ayarli.best_epoch.liste", "best_epoch_liste", MODEL_AD["lightgcn-ayarli"], be, "epoch", ";".join(rel(DWS / "runs" / r / ".done") for r in H10_RUNS),
        "metrics.best_epoch (seed 2020..2024)", min=min(be), max=max(be), medyan=float(np.median(be)),
        sabirla_duran_seed=int(sum(e_ - b_ == 27 for b_, e_ in zip(be, ep))), tavanda_kesilen=int(sum(e_ >= 300 for e_ in ep)), run_ids=H10_RUNS,
        eksen="ayarli eksen (Tur 4b, H10)", tanim="epoch_sayisi - best_epoch == 27 -> sabir (25) kuraliyla durdu; tavan epochs=300")
    T3["lightgcn-ayarli"] = ("H10", H10_RUNS, r25, "lightgcn-varsayilan-r10-s25")

# ---------------------------------------------------------------- (i.6b) eksen içi karşılaştırmalar (Tablo 3 / Şekil 2): her eksen x metrik için
# referans = eksenin en yüksek ortalamalı modeli (yon: yuksek); diğer modeller referansa karşı aynı tohumda eşleştirilmiş.
EKSEN = {"varsayilan": [(m, T1_BEKLENEN[f"{m}-varsayilan"], f"{m}-varsayilan") for m in ["bpr", "itemknn", "neumf", "lightgcn"]]}
if "lightgcn-ayarli" in T3:
    EKSEN["ayarli"] = [(m, T3[f"{m}-ayarli"][1], f"{m}-ayarli") for m in ["bpr", "itemknn", "neumf", "lightgcn"]]
EKSEN_REF = {}
for eks, uyeler in EKSEN.items():
    for m in ["valid_recall@10", "valid_ndcg@10"]:
        km = m.replace("valid_", "")
        ort = {var: float(np.mean([mget(r, m) for r in runs])) for _, runs, var in uyeler}
        ref = max(ort, key=ort.get)
        assert sorted(ort.values())[-1] > sorted(ort.values())[-2], (eks, m, "en iyide esitlik")
        EKSEN_REF[(eks, km)] = ref
        rec(f"EK.{eks}.{km}.referans", f"eksen_en_iyi_{km}", MODEL_AD[ref], ref, "", ";".join(rel(DWS / "runs" / r / ".done") for _, runs, _ in uyeler for r in runs),
            f"metrics.{m}; 4 modelin 5-tohum ortalamasi, en buyugu", ortalamalar={MODEL_AD[v]: r6(x) for v, x in ort.items()}, yon="yuksek", eksen=eks,
            aciklama="Tablo 3 / Sekil 2 eslestirilmis karsilastirmalarin eksen-ici referansi (dogrulama ortalamasina gore; test'e bakilmadan)")
        ref_runs = next(runs for _, runs, var in uyeler if var == ref)
        for mod, runs, var in uyeler:
            if var == ref:
                continue
            esles_kaydet(f"EK.{eks}.{KISA[var]}_eksi_{KISA[ref]}", f"{MODEL_AD[var]} - {MODEL_AD[ref]}", runs, ref_runs, f"{eks} eksen ici (referans: {MODEL_AD[ref]})",
                         metrikler=[m])
# çapraz denetim: varsayılan eksen BPR referanslıysa EK.* = V.esl.* (DWS tur1-eslesmis.csv) ile aynı olmalı
EVI_ = {k["id"]: k for k in KAYIT}
for km in ["recall@10", "ndcg@10"]:
    if EKSEN_REF[("varsayilan", km)] == "bpr-varsayilan":
        for k in ["itemknn", "neumf", "lightgcn"]:
            a_, b_ = EVI_[f"EK.varsayilan.{k}_eksi_bpr.{km}.fark"], EVI_[f"V.esl.{k}_eksi_bpr.{km}.fark"]
            assert abs(a_["deger"] - b_["deger"]) < 2e-4, (k, km, a_["deger"], b_["deger"])
            assert abs(EVI_[f"EK.varsayilan.{k}_eksi_bpr.{km}.p_t"]["deger"] - EVI_[f"V.esl.{k}_eksi_bpr.{km}.p_t"]["deger"]) < 2e-3, (k, km)
# eksen farkı: aynı model, ayarlı - varsayılan (Tur 1), aynı tohum
if "ayarli" in EKSEN:
    for mod in ["bpr", "itemknn", "neumf", "lightgcn"]:
        esles_kaydet(f"EK.eksen_farki.{mod}", f"{MODEL_AD[mod + '-ayarli']} - {MODEL_AD[mod + '-varsayilan']}", T3[f"{mod}-ayarli"][1],
                     T1_BEKLENEN[f"{mod}-varsayilan"], "eksen farki (ayarli - varsayilan, ayni model)", metrikler=["valid_recall@10", "valid_ndcg@10"],
                     not_="ayarli eksen = secim olcutu R@10 + sabir 25 + secilen hp; varsayilan eksen = MRR@10 + sabir 10 + RecBole varsayilani")
    # modeller arası ek çiftler (şef doğrulaması; H10 tez düzeyi ön-kayıt lightgcn-ayarli >= bpr-ayarli)
    esles_kaydet("A.esl.lightgcn_ayarli_eksi_bpr_ayarli", "LightGCN (ayarli) - BPR (ayarli)", T3["lightgcn-ayarli"][1], T3["bpr-ayarli"][1],
                 "ayarli eksen, modeller arasi (H10 tez duzeyi on-kayit)", metrikler=["valid_recall@10", "valid_ndcg@10"])
    for a_, b_ in [("lightgcn", "itemknn"), ("lightgcn", "neumf"), ("bpr", "itemknn"), ("bpr", "neumf")]:
        esles_kaydet(f"A.esl.{a_}_ayarli_eksi_{b_}_ayarli", f"{MODEL_AD[a_ + '-ayarli']} - {MODEL_AD[b_ + '-ayarli']}", T3[f"{a_}-ayarli"][1], T3[f"{b_}-ayarli"][1],
                     "ayarli eksen, modeller arasi", metrikler=["valid_recall@10", "valid_ndcg@10"])

# ---------------------------------------------------------------- (i.6c) deterministik tekrarlar (tüm en_yeni_kosum çağrılarından sonra)
for (var, s), lst in sorted(DET_TEKRAR.items()):
    md5 = {r: hashlib.md5((DWS / "runs" / r / "per_user_valid.csv").read_bytes()).hexdigest() for r in lst if (DWS / "runs" / r / "per_user_valid.csv").exists()}
    rec(f"S.det.{KISA[var]}.tekrar.s{s}", "deterministik_tekrar_max_fark", MODEL_AD[var], 0.0, "", ";".join(rel(DWS / "runs" / r / ".done") for r in lst),
        "metrics.{valid_recall,ndcg,mrr,hit@10, best_epoch, epoch_sayisi}", seed=s, run_ids=lst, n_kosum=len(lst),
        per_user_md5_ayni=(len(set(md5.values())) == 1 if len(md5) == len(lst) else None), eksen="determinizm",
        aciklama="ayni (varyant, seed) icin birden cok rc=0 kosum; en yenisi secildi, digerleriyle bit-bit ayni (assert)")
for cvar, lst in TEKRAR_ESLEME.items():
    _md5 = lambda r: hashlib.md5((DWS / "runs" / r / "per_user_valid.csv").read_bytes()).hexdigest()
    md5ok = all(_md5(a) == _md5(b) for _, a, b in lst)
    rec(f"S.det.{KISA[cvar]}.capraz_referans_tekrar", "capraz_referans_tekrar_bit_bit_ayni_seed_sayisi", MODEL_AD[cvar], len(lst), "seed",
        ";".join(rel(DWS / "runs" / x / ".done") for _, a, b in lst for x in (a, b)), "metrics (6 alan) bit-bit esit (assert) + per_user_valid.csv md5",
        n=5, per_user_md5_ayni=md5ok, run_ids=[x for _, a, b in lst for x in (a, b)], eksen="determinizm (Tur 4 capraz referans)",
        aciklama="tur4 kuyrugundaki capraz referans tekrarlar Tur 3 kart kosumlariyla ozdes; kayitlar Tur 3 kart kosumlarindan")

# ---------------------------------------------------------------- (i.8) K5 test (tek açılış): yalnız 8 varyant x 5 tohum TAMAMSA TE.* kayıtları
TEST_REF = {(mod, eks): list(runs) for eks, uyeler in EKSEN.items() for mod, runs, _ in uyeler}
TEST_DURUM = kanit_test.durum(DWS / "runs", DWS / "preregistration" / "queues" / "k5-test.jsonl", SEEDS)
if TEST_DURUM["tamam"] and "ayarli" in EKSEN:
    TEST_IZIN[0] = True
    kanit_test.kayitlar(DWS / "runs", DWS / "preregistration" / "queues" / "k5-test.jsonl", SEEDS, TEST_REF, dict(EKSEN_REF), rec, rel, MODEL_AD, KISA, TEST_DURUM)
    hakem1_ekler.te_istatistik(KAYIT, rec, SEEDS)  # hakem tur 1: test %95 GA + TOST ±0.008 (ayarlı LightGCN − BPR)
    TEST_IZIN[0] = False

# ---------------------------------------------------------------- (i.7) elenen koşumlar (izlenebilirlik)
for run, neden in sorted(ELENEN.items()):
    if "duman" in neden:
        continue
    rec(f"X.elenen.{run}", "kosum_gecersiz", run.split("_", 1)[1], neden, "", rel(DWS / "runs" / run), ".done / rc", run_ids=[run], leaderboard=False,
        aciklama="seçim kuralı: rc=0 + metrics.json + duman degil; bu kosum kanit DEGIL")

# ---------------------------------------------------------------- (h) koşum maliyetleri
kuyruk_top = {}
for d in sorted((DWS / "runs").iterdir()):
    if not d.is_dir():
        continue
    try:
        c = json.loads((d / "config.json").read_text(encoding="utf-8"))
    except Exception:
        continue
    q = c.get("kuyruk")
    if q in ("k3-baseline", "k3-baseline-tekrar", "tur1", "tur1-v2", "tur1-v2-devam", "tur2", "tur3", "tur3-arama",
             "tur4-sabir", "tur4-sabir-devam", "tur4-sabir-devam2", "tur4-arama", "tur4"):
        if (d / ".done").exists():
            kuyruk_top.setdefault(q, []).append((d.name, float(done(d.name)["sure_sn"])))
for q, lst in kuyruk_top.items():
    rec(f"C.kuyruk.{q}.sure_toplam", "kuyruk_damgali_kosum_suresi_toplami", "-", round(sum(x for _, x in lst) / 3600, 4), "CPU-saat",
        "DWS/runs/*/.done", f"sure_sn toplami, config.json kuyruk={q}", n_kosum=len(lst), run_ids=[x for x, _ in lst])
for s, run in TESHIS.items():
    hb = json.loads((DWS / "runs" / run / ".heartbeat").read_text(encoding="utf-8"))
    rec(f"C.teshis.s{s}.gecen_sn", "teshis_kosum_gecen_sure", "LightGCN (teshis)", hb["gecen_sn"], "s", rel(DWS / "runs" / run / ".heartbeat"), "gecen_sn (son heartbeat)",
        run_ids=[run], kanit_turu="teshis", damga="yok")
for var in T1_BEKLENEN:
    runs = T1_BEKLENEN[var]
    ms = [done(r)["metrics"] for r in runs]
    srcs = ";".join(rel(DWS / "runs" / r / ".done") for r in runs)
    rec(f"C.{KISA[var]}.sure_ort", "kosum_suresi_ort", MODEL_AD[var], r6(np.mean([done(r)["sure_sn"] for r in runs])), "s", srcs, "sure_sn, 5 seed ort", n=5, run_ids=runs,
        not_="s2024 BPR kosumu K3 kuyrugundan (000419)")
    rec(f"C.{KISA[var]}.epoch_tren_ort_sn", "epoch_egitim_suresi_ort", MODEL_AD[var], r6(np.mean([m["epoch_tren_ort_sn"] for m in ms])), "s", srcs, "metrics.epoch_tren_ort_sn, 5 seed ort", n=5, run_ids=runs)
    rec(f"C.{KISA[var]}.epoch_deger_ort_sn", "epoch_degerlendirme_suresi_ort", MODEL_AD[var], r6(np.mean([m["epoch_deger_ort_sn"] for m in ms])), "s", srcs, "metrics.epoch_deger_ort_sn, 5 seed ort", n=5, run_ids=runs)
    rec(f"C.{KISA[var]}.epoch_sayisi_ort", "epoch_sayisi_ort", MODEL_AD[var], r6(np.mean([m["epoch_sayisi"] for m in ms])), "epoch", srcs, "metrics.epoch_sayisi, 5 seed ort", n=5, run_ids=runs)
    rec(f"C.{KISA[var]}.n_param", "parametre_sayisi", MODEL_AD[var], ms[0]["n_param"], "", rel(DWS / "runs" / runs[0] / ".done"), "metrics.n_param", run_ids=[runs[0]])
for cvar, (hip, evar, rows) in T2.items():
    runs = [r["run_cocuk"] for _, r in rows]
    rec(f"C.{KISA[cvar]}.sure_ort", "kosum_suresi_ort", MODEL_AD[cvar], r6(np.mean([done(r)["sure_sn"] for r in runs])), "s",
        ";".join(rel(DWS / "runs" / r / ".done") for r in runs), "sure_sn, 5 seed ort", n=5, run_ids=runs)
YENI_SETLER = [("itemknn-varsayilan-r10", R10["itemknn-varsayilan-r10"])] + [(f"{m}-varsayilan-r10-s25", P4[m][1]) for m in P4] + \
              [(cv, v[1]) for cv, v in T3.items()]
for var, runs in YENI_SETLER:
    ms = [done(r)["metrics"] for r in runs]
    srcs = ";".join(rel(DWS / "runs" / r / ".done") for r in runs)
    rec(f"C.{KISA[var]}.sure_ort", "kosum_suresi_ort", MODEL_AD[var], r6(np.mean([done(r)["sure_sn"] for r in runs])), "s", srcs, "sure_sn, 5 seed ort", n=5, run_ids=list(runs))
    rec(f"C.{KISA[var]}.epoch_sayisi_ort", "epoch_sayisi_ort", MODEL_AD[var], r6(np.mean([m["epoch_sayisi"] for m in ms])), "epoch", srcs, "metrics.epoch_sayisi, 5 seed ort",
        n=5, run_ids=list(runs))
    rec(f"C.{KISA[var]}.n_param", "parametre_sayisi", MODEL_AD[var], ms[0]["n_param"], "", rel(DWS / "runs" / runs[0] / ".done"), "metrics.n_param", run_ids=[runs[0]])
for mod, (run, ej, _) in ARAMA.items():
    rec(f"C.arama.{mod}.sure_sn", "arama_kosum_suresi", f"arama-{mod}", done(run)["sure_sn"], "s", rel(DWS / "runs" / run / ".done"), "sure_sn", run_ids=[run],
        n_deneme=ej["gerceklesen_deneme"])

# ---------------------------------------------------------------- (j) hakem turu 1 ekleri (yeni önekler; eski kayıtlara dokunmaz)
HAKEM1 = hakem1_ekler.uret(globals())

# ---------------------------------------------------------------- (k) K6 (2026-10-13): Tur 5 (H11 EASE^R, H12 MultiVAE), Holm v2, test ikinci açılışı (TE2.*), EASE kırılımı
TUR5 = tur5_ekler.uret(globals(), HAKEM1)

# ---------------------------------------------------------------- (l) Faz 5 (2026-10-14, hakem-yeni-tur1): yeni id'ler; eski kayıtlar değişmez
faz5_ekler.uret(globals(), HAKEM1, TUR5)

# ---------------------------------------------------------------- (m) H14 kapasite kartı (2026-10-15; yalnız doğrulama; sonuclar/h14-kapasite.json yoksa atlanır)
h14_ekler.uret(globals())

# ---------------------------------------------------------------- yaz (şef 'terk' işaretlerini koru)
cihaz = done(K3["baseline"][0])["metrics"]["cihaz"]
cikti = Path(os.environ.get("KANIT_CIKTI", MWS / "results" / "evidence.json"))  # KANIT_CIKTI yalniz sahte-veri sinamasi icin
eski = {}
if cikti.exists():
    try:
        eski = {k["id"]: k for k in json.loads(cikti.read_text(encoding="utf-8")).get("kayitlar", [])}
    except Exception:
        eski = {}
for k in KAYIT:
    e = eski.get(k["id"])
    if e and e.get("durum") == "terk" and k.get("durum") != "terk":
        k["durum"] = "terk"
        for f in ("paradigma", "terk_gerekcesi"):
            if f in e:
                k[f] = e[f]
# önceki geçişte 'elenen' olup artık geçerli olan koşumlar: kaydı silme, terk olarak taşı (izlenebilirlik; evidence-contract)
_yeni_ids = {k["id"] for k in KAYIT}
for i, e in sorted(eski.items()):
    if i.startswith("X.elenen.") and i not in _yeni_ids:
        run = i[len("X.elenen."):]
        dn_ = DWS / "runs" / run / ".done"
        rc_ = json.loads(dn_.read_text(encoding="utf-8")).get("rc") if dn_.exists() else None
        e = dict(e); e["durum"] = "terk"; e["paradigma"] = "gecis-durumu (elenme kalkti)"
        e["terk_gerekcesi"] = (f"onceki geciste '{e['deger']}' diye elendi; bu geciste .done rc={rc_}"
                               + (" + en_iyi.json var -> AR." + run.split('_', 1)[1].split('-', 1)[1].rsplit('_', 1)[0] + ".* gecerli kayitlar" if 'arama-' in run else " -> secim kuralina girdi"))
        KAYIT.append(e)
for k in KAYIT:
    if "not_" in k:
        k["not"] = k.pop("not_")
out = {"deney_meta": {"donanim": cihaz, "yazilim": "RecBole 1.2.1, Python 3.11.17, torch 2.5.1+cpu (data_manifest.md)",
                      "tarih": "2026-10-11", "tekrar_sayisi": 5, "seedler": SEEDS,
                      "kosul": "ML-100K, RS 8:1:1, RO, kullaniciya gore gruplu, tam siralama; seed hem bolmeyi hem baslatmayi degistirir (eslestirilmis). "
                              + ("Test metrikleri YALNIZ TE.* kayitlarinda (K5 tek acilis, 40/40 kosum; valid metrikleri ebeveynle bit-bit ayni assert)." if TEST_DURUM["tamam"] and "ayarli" in EKSEN
                                 else "YALNIZ VALIDATION: hicbir test_ metrigi yok (K5 test " + TEST_DURUM["ozet"] + "; kismi veriyle TE.* uretilmez)."),
                      "kapsam": ("Faz 2 (3. gecis, 2026-10-11): veri, literatur capasi, K3 replikasyon, K3.5 hata analizi, Tur 1 varsayilan eksen, Tur 2 secim metrigi kollari "
                                 "(+alt_grup, determinizm), Tur 3 ayarli eksen H07-H09, Tur 4a sabir ablasyonu, Tur 4b H10 (+4 arama en_iyi.json), eksen ici karsilastirmalar (EK.*), "
                                 f"LightGCN teshis, maliyet. H10 (LightGCN ayarli): {H10_DURUM}. K5 test: {TEST_DURUM['ozet']}. "
                                 "Hakem turu 1 ekleri (hakem1_ekler.py): RP.* oynatma (sabir 1-25, ayarli egrilerde sabir 10, arama denemeleri), SH.* sira/Shapley, "
                                 "BT.* bagimsiz tohum s2022-2024, ST.* GA/TOST/Holm, ND.* NDCG ayrismasi, KS.* kesik kurali, LIT.*/D.* kaynaksiz sayilar, H.* kart on-kayitlari, "
                                 "DG.* post-hoc s2019 teshisi, TE.ST.* test GA/TOST."),
                      "dws": str(DWS).replace("\\", "/"), "kaynak_dosya_onek": "DWS/ = deney workspace koku",
                      "std_tanimi": "std = seedler arasi orneklem std (ddof=1); eslestirilmis kayitlarda std = sd_fark",
                      "uretici": "evidence/scripts/build_evidence.py"},
       "kayitlar": KAYIT}
cikti.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
n_terk = sum(1 for k in KAYIT if k["durum"] == "terk")
print(f"kayit: {len(KAYIT)} (gecerli {len(KAYIT) - n_terk}, terk {n_terk}) -> {cikti}")
for onek, var, zs in z2_tablo:
    k = [z["kayip"] for z in zs]
    print(f"Z2 {onek} {var}: {np.mean(k):.4f} +- {np.std(k, ddof=1):.4f}  seed: {k}")
EVI = {k["id"]: k for k in KAYIT}
for mod in P4:
    a, b = EVI[f"S.{mod}_r10.recall@10.ort"] if mod != "itemknn" else None, EVI[f"P.{mod}_s25.recall@10.ort"]
    f, p, n = EVI[f"P.esl.{mod}_s25_eksi_r10.recall@10.fark"], EVI[f"P.esl.{mod}_s25_eksi_r10.recall@10.p_t"], EVI[f"P.esl.{mod}_s25_eksi_r10.recall@10.pozitif_seed_sayisi"]
    print(f"sabir {mod}: r10 {a['deger']:.4f}+-{a['std']:.4f} -> s25 {b['deger']:.4f}+-{b['std']:.4f}  D {f['deger']:+.4f} p={p['deger']} poz {n['deger']}/5"
          f"  best_epoch s25 {EVI[f'P.{mod}_s25.best_epoch.liste']['deger']}")
for cv in T3:
    k = KISA[cv]
    for base in [f"A.esl.{k}_eksi_kart_ebeveyn", f"A.esl.{k}_eksi_s25"]:
        if f"{base}.recall@10.fark" in EVI:
            print(f"{base}: D {EVI[base + '.recall@10.fark']['deger']:+.5f} p={EVI[base + '.recall@10.p_t']['deger']} poz {EVI[base + '.recall@10.pozitif_seed_sayisi']['deger']}/5")
print("K5 test:", TEST_DURUM["ozet"])
print("H10:", H10_DURUM, "| elenen (duman haric):", sorted(r for r, n in ELENEN.items() if "duman" not in n))
