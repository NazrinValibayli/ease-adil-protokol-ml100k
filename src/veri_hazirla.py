# -*- coding: utf-8 -*-
"""K2 / V1-V2: MovieLens-100K programatik indirme + butunluk + orijinalle tutarlilik.

Calistirma (Git Bash):
  PYTHONIOENCODING=utf-8 python scripts/veri_hazirla.py

Yaptiklari
 1. RecBole indiricisinin S3 adresini dener (2026-10-09: HTTP 403). RecBole 1.2.1 ml-100k icin
    data_path'i yok sayip paket ici dataset_example/ml-100k'yi kullanir; bu dosyalar wheel
    RECORD sha256 + GitHub v1.2.1 ile dogrulanir ve data/ml-100k/ altina kopyalanir.
 2. Orijinal GroupLens ml-100k.zip (+ resmi .md5) -> data/raw/ ; MD5 dogrular, guvenli acar.
 3. Tum dosyalar icin SHA256 + bayt + satir sayisi.
 4. RecBole .inter / .user / .item  <->  GroupLens u.data / u.user / u.item tuple esitligi.
 5. Ciktisi: data/veri_hazirla.json
Tekrar calistirilabilir: dosyalar varsa yeniden indirmez, yalniz dogrular.
"""
import hashlib
import json
import os
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
DATA = WS / "data"
RAW = DATA / "raw"
RB_DIR = DATA / "ml-100k"
GL_URL = "https://files.grouplens.org/datasets/movielens/ml-100k.zip"
GL_MD5_URL = GL_URL + ".md5"
GH_RAW = "https://raw.githubusercontent.com/RUCAIBox/RecBole/v1.2.1/recbole/dataset_example/ml-100k/"


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def nlines(p):
    with open(p, "rb") as f:
        return sum(1 for _ in f)


def file_table(root):
    rows = []
    for p in sorted(root.rglob("*")):
        if p.is_file():
            rows.append({"yol": p.relative_to(DATA).as_posix(), "bayt": p.stat().st_size,
                         "satir": nlines(p), "sha256": sha256(p)})
    return rows


CTX = None


def ctx():
    """TLS dogrulamasi ACIK; Windows sertifika deposunda GroupLens zinciri eksik oldugu icin
    certifi CA paketi kullanilir (dogrulama kapatilmaz)."""
    global CTX
    if CTX is None:
        import ssl
        import certifi
        CTX = ssl.create_default_context(cafile=certifi.where())
    return CTX


def fetch(url, dst):
    with urllib.request.urlopen(url, context=ctx(), timeout=60) as r, open(dst, "wb") as f:
        f.write(r.read())


def b64sha256(p):
    import base64
    h = hashlib.sha256(open(p, "rb").read()).digest()
    return base64.urlsafe_b64encode(h).rstrip(b"=").decode()


def recbole_source():
    """RecBole 1.2.1 ml-100k kaynagi.

    (a) RecBole indiricisi denenir: url.yaml'daki S3 adresi (Dataset._download'in kullandigi).
    (b) RecBole 1.2.1 Config._set_default_parameters, dataset=='ml-100k' ise data_path'i YOK SAYAR
        ve paket icindeki recbole/dataset_example/ml-100k/ dizinini kullanir -> deneylerin fiilen
        okudugu dosyalar bunlardir (PyPI wheel'i ile `uv pip install recbole==1.2.1` kurulumu).
        Bu dosyalar wheel RECORD sha256'si ile ve GitHub v1.2.1 etiketiyle dogrulanip
        data/ml-100k/ altina kopyalanir.
    """
    import shutil
    import yaml
    import recbole
    from recbole.config import Config

    log = {}
    pkg = Path(recbole.__file__).parent
    url = yaml.safe_load(open(pkg / "properties/dataset/url.yaml", encoding="utf-8"))["ml-100k"]
    log["recbole_url_yaml"] = url
    try:
        with urllib.request.urlopen(url, context=ctx(), timeout=30) as r:
            log["recbole_s3_durum"] = f"HTTP {r.status}"
    except Exception as e:  # noqa
        log["recbole_s3_durum"] = f"{type(e).__name__}: {str(e)[:120]}"
    log["recbole_s3_deneme_zamani"] = time.strftime("%Y-%m-%d %H:%M:%S")

    cfg = Config(model="BPR", dataset="ml-100k", config_dict={"data_path": str(DATA)})
    log["config_data_path_override"] = str(DATA)
    log["config_data_path_cozulen"] = str(Path(cfg["data_path"]).resolve())
    log["override_yok_sayildi"] = Path(cfg["data_path"]).resolve() != (DATA / "ml-100k").resolve()

    src = pkg / "dataset_example" / "ml-100k"
    dist = next(pkg.parent.glob("recbole-*.dist-info"))
    record = {}
    for line in open(dist / "RECORD", encoding="utf-8"):
        parts = line.strip().rsplit(",", 2)
        if "dataset_example/ml-100k/" in parts[0]:
            record[Path(parts[0]).name] = (parts[1].split("=", 1)[1], int(parts[2]))
    gh_dir = RAW / "recbole_github_v1.2.1"
    gh_dir.mkdir(parents=True, exist_ok=True)
    RB_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    for f in sorted(src.iterdir()):
        gh = gh_dir / f.name
        if not gh.exists():
            fetch(GH_RAW + f.name, gh)
        dst = RB_DIR / f.name
        if not dst.exists() or sha256(dst) != sha256(f):
            shutil.copy2(f, dst)
        rec_b64, rec_size = record[f.name]
        rows.append({"dosya": f.name,
                     "paket_sha256": sha256(f),
                     "wheel_RECORD_eslesme": b64sha256(f) == rec_b64 and f.stat().st_size == rec_size,
                     "github_v1.2.1_eslesme": sha256(gh) == sha256(f),
                     "ws_kopya_eslesme": sha256(dst) == sha256(f)})
    log["paket_dizini"] = str(src)
    log["dogrulama"] = rows
    return log


def grouplens_download():
    RAW.mkdir(parents=True, exist_ok=True)
    zp = RAW / "ml-100k.zip"
    info = {"url": GL_URL, "indirildi_bu_kosumda": False}
    if not zp.exists():
        fetch(GL_URL, zp)
        info["indirildi_bu_kosumda"] = True
    try:
        with urllib.request.urlopen(GL_MD5_URL, context=ctx(), timeout=30) as r:
            txt = r.read().decode("utf-8", "replace").strip()
        (RAW / "ml-100k.zip.md5").write_text(txt + "\n", encoding="utf-8")
        info["resmi_md5_metni"] = txt
        info["resmi_md5"] = txt.split()[-1]
    except Exception as e:  # noqa
        info["resmi_md5_hata"] = repr(e)
    info["olculen_md5"] = md5(zp)
    info["olculen_sha256"] = sha256(zp)
    info["bayt"] = zp.stat().st_size
    info["md5_eslesme"] = info.get("resmi_md5", "").lower() == info["olculen_md5"]
    out = RAW
    with zipfile.ZipFile(zp) as z:
        for m in z.infolist():  # zip-slip denetimi
            tgt = (out / m.filename).resolve()
            if not str(tgt).startswith(str(out.resolve())):
                raise RuntimeError(f"guvensiz zip girdisi: {m.filename}")
        if not (RAW / "ml-100k" / "u.data").exists():
            z.extractall(out)
        info["zip_girdi_sayisi"] = len(z.infolist())
    return info


def read_tsv(p, enc="utf-8", sep="\t", header=False):
    rows = []
    with open(p, encoding=enc) as f:
        if header:
            hdr = f.readline().rstrip("\n").split(sep)
        for line in f:
            line = line.rstrip("\n")
            if line:
                rows.append(line.split(sep))
    return (hdr, rows) if header else rows


def consistency():
    res = {}
    # etkilesimler
    hdr, rb = read_tsv(RB_DIR / "ml-100k.inter", header=True)
    gl = read_tsv(RAW / "ml-100k" / "u.data")
    norm = lambda r: (int(r[0]), int(r[1]), int(float(r[2])), int(float(r[3])))  # noqa
    rbs, gls = [norm(r) for r in rb], [norm(r) for r in gl]
    res["inter_basligi"] = hdr
    res["recbole_inter_satir"] = len(rbs)
    res["grouplens_udata_satir"] = len(gls)
    res["inter_tuple_kume_esit"] = sorted(rbs) == sorted(gls)
    res["recbole_tekil_kullanici"] = len({r[0] for r in rbs})
    res["recbole_tekil_oge"] = len({r[1] for r in rbs})
    res["grouplens_tekil_kullanici"] = len({r[0] for r in gls})
    res["grouplens_tekil_oge"] = len({r[1] for r in gls})
    pairs = [(r[0], r[1]) for r in rbs]
    res["tekrarli_user_item_cifti"] = len(pairs) - len(set(pairs))
    res["rating_dagilimi"] = {str(k): sum(1 for r in rbs if r[2] == k) for k in range(1, 6)}
    ts = [r[3] for r in rbs]
    res["timestamp_min"], res["timestamp_max"] = min(ts), max(ts)
    res["tarih_min_utc"] = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(min(ts)))
    res["tarih_max_utc"] = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(max(ts)))
    # kullanici dosyasi
    uh, ru = read_tsv(RB_DIR / "ml-100k.user", header=True)
    gu = read_tsv(RAW / "ml-100k" / "u.user", sep="|")
    res["user_basligi"] = uh
    res["recbole_user_satir"], res["grouplens_uuser_satir"] = len(ru), len(gu)
    res["user_id_kumesi_esit"] = {int(r[0]) for r in ru} == {int(r[0]) for r in gu}
    res["user_tuple_esit"] = sorted(tuple(r[:5]) for r in ru) == sorted(tuple(r[:5]) for r in gu)
    # oge dosyasi
    ih, ri = read_tsv(RB_DIR / "ml-100k.item", header=True)
    gi = read_tsv(RAW / "ml-100k" / "u.item", enc="latin-1", sep="|")
    res["item_basligi"] = ih
    res["recbole_item_satir"], res["grouplens_uitem_satir"] = len(ri), len(gi)
    res["item_id_kumesi_esit"] = {int(r[0]) for r in ri} == {int(r[0]) for r in gi}
    # u.info resmi sayilar
    res["grouplens_u_info"] = (RAW / "ml-100k" / "u.info").read_text(encoding="latin-1").split()
    return res


def main():
    t0 = time.time()
    out = {"tarih": time.strftime("%Y-%m-%d %H:%M:%S"), "ws": str(WS)}
    out["recbole_kaynak"] = recbole_source()
    out["grouplens_indirme"] = grouplens_download()
    out["dosyalar_recbole"] = file_table(RB_DIR)
    out["dosyalar_grouplens"] = file_table(RAW)
    out["tutarlilik"] = consistency()
    tot = sum(r["bayt"] for r in out["dosyalar_recbole"] + out["dosyalar_grouplens"])
    out["toplam_bayt"] = tot
    import recbole, torch, numpy, pandas  # noqa
    out["surumler"] = {"python": sys.version.split()[0], "recbole": recbole.__version__,
                       "torch": torch.__version__, "numpy": numpy.__version__,
                       "pandas": pandas.__version__}
    out["sure_sn"] = round(time.time() - t0, 1)
    (DATA / "veri_hazirla.json").write_text(json.dumps(out, ensure_ascii=False, indent=2),
                                           encoding="utf-8")
    print(json.dumps(out["tutarlilik"], ensure_ascii=False, indent=1))
    print(json.dumps({k: v for k, v in out["grouplens_indirme"].items()}, indent=1))
    print("recbole:", json.dumps(out["recbole_kaynak"], ensure_ascii=False, indent=1))
    for r in out["dosyalar_recbole"] + out["dosyalar_grouplens"]:
        print(f'{r["yol"]:<32}{r["bayt"]:>10}{r["satir"]:>8}  {r["sha256"]}')


if __name__ == "__main__":
    os.chdir(DATA)  # RecBole'un goreli ./log ./saved yazimlari WS/data altinda kalsin
    main()
