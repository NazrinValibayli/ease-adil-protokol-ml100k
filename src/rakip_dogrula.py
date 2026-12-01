# -*- coding: utf-8 -*-
"""K3 / R1-R2: Rakip (RecBole 1.2.1) kurulumunun resmi kaynakla AYNI ve DOKUNULMAMIS oldugunu dogrular.

Calistirma (Git Bash, WS kokunden):
  PYTHONIOENCODING=utf-8 python -I -X utf8 scripts/rakip_dogrula.py

Uc kontrol:
  1) PyPI wheel'i (recbole-1.2.1-py3-none-any.whl) rakip/wheel/ altina indirilir; sha256'si PyPI JSON'daki
     digest ile karsilastirilir.
  2) Kurulu paketin dist-info/RECORD'undaki her dosyanin sha256'si diskteki dosyayla karsilastirilir
     (site-packages icinde DEGISIKLIK YOK kaniti) ve kurulu RECORD wheel icindeki RECORD ile ayni mi bakilir.
  3) Cekirdek kaynak dosyalar GitHub tag v1.2.1 @ 9a6f63d... raw iceriginin sha256'siyla karsilastirilir
     (PyPI wheel'i == GitHub tag kodu kaniti).
Cikti: rakip/rakip_butunluk.json. rc=0 hepsi esit; rc=1 herhangi bir fark.
"""
import base64
import csv
import hashlib
import io
import json
import sys
import urllib.request
import zipfile
from datetime import datetime
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
RAKIP = WS / "env" / "recbole"
COMMIT = "9a6f63d8d4a5b989fe27955a833f813a6d86041e"
WHEEL = "recbole-1.2.1-py3-none-any.whl"
CEKIRDEK = [
    "recbole/__init__.py",
    "recbole/quick_start/quick_start.py",
    "recbole/config/configurator.py",
    "recbole/trainer/trainer.py",
    "recbole/utils/utils.py",
    "recbole/utils/logger.py",
    "recbole/evaluator/metrics.py",
    "recbole/evaluator/collector.py",
    "recbole/evaluator/evaluator.py",
    "recbole/data/utils.py",
    "recbole/data/dataset/dataset.py",
    "recbole/data/dataloader/general_dataloader.py",
    "recbole/sampler/sampler.py",
    "recbole/model/general_recommender/bpr.py",
    "recbole/model/general_recommender/itemknn.py",
    "recbole/model/general_recommender/neumf.py",
    "recbole/model/general_recommender/lightgcn.py",
    "recbole/model/loss.py",
    "recbole/model/init.py",
    "recbole/properties/overall.yaml",
    "recbole/properties/dataset/ml-100k.yaml",
    "recbole/properties/model/BPR.yaml",
    "recbole/properties/model/ItemKNN.yaml",
    "recbole/properties/model/NeuMF.yaml",
    "recbole/properties/model/LightGCN.yaml",
]


def get(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    import recbole
    sp = Path(recbole.__file__).resolve().parents[1]
    dist = sp / "recbole-1.2.1.dist-info"
    out = {"tarih": datetime.now().isoformat(timespec="seconds"), "commit": COMMIT,
           "site_packages": str(sp), "recbole_surum": recbole.__version__}
    hata = []

    # 1) wheel
    meta = json.loads(get("https://pypi.org/pypi/recbole/1.2.1/json"))
    pypi = {u["filename"]: u for u in meta["urls"]}[WHEEL]
    wd = RAKIP / "wheel"
    wd.mkdir(parents=True, exist_ok=True)
    wpath = wd / WHEEL
    if not wpath.exists():
        wpath.write_bytes(get(pypi["url"]))
    wb = wpath.read_bytes()
    out["wheel"] = {"dosya": str(wpath.relative_to(WS)), "url": pypi["url"], "boyut": len(wb),
                    "sha256_olculen": sha(wb), "sha256_pypi": pypi["digests"]["sha256"],
                    "eslesti": sha(wb) == pypi["digests"]["sha256"], "yukleme": pypi.get("upload_time_iso_8601")}
    if not out["wheel"]["eslesti"]:
        hata.append("wheel sha256 PyPI ile uyusmuyor")

    # 2) RECORD
    with zipfile.ZipFile(io.BytesIO(wb)) as z:
        wrec = z.read("recbole-1.2.1.dist-info/RECORD").decode("utf-8")
    kurulu_rec = (dist / "RECORD").read_text(encoding="utf-8")
    wrows = {r[0]: r[1] for r in csv.reader(io.StringIO(wrec)) if r and r[1]}
    krows = {r[0]: r[1] for r in csv.reader(io.StringIO(kurulu_rec)) if r and r[1]}
    eksik, farkli, n = [], [], 0
    for yol, h in wrows.items():
        if yol.endswith("RECORD"):
            continue
        p = sp / yol
        if not p.exists():
            eksik.append(yol)
            continue
        algo, b64 = h.split("=", 1)
        d = base64.urlsafe_b64encode(hashlib.new(algo, p.read_bytes()).digest()).rstrip(b"=").decode()
        n += 1
        if d != b64:
            farkli.append(yol)
    ortak_fark = [k for k in wrows if k in krows and wrows[k] != krows[k]]
    out["record"] = {"wheel_record_dosya": len(wrows), "denetlenen": n, "eksik": eksik, "degismis": farkli,
                     "kurulu_record_wheel_record_farki": ortak_fark,
                     "sha256_kurulu_RECORD": sha(kurulu_rec.encode("utf-8"))}
    if eksik or farkli or ortak_fark:
        hata.append(f"RECORD: eksik {len(eksik)}, degismis {len(farkli)}, record farki {len(ortak_fark)}")

    # 3) GitHub tag
    gh = []
    for yol in CEKIRDEK:
        url = f"https://raw.githubusercontent.com/RUCAIBox/RecBole/{COMMIT}/{yol}"
        uzak = get(url)
        yerel = (sp / yol).read_bytes()
        # git checkout satir sonu donusumu yok (raw = depodaki bayt); CRLF farkina karsi normalize de raporlanir
        es = sha(uzak) == sha(yerel)
        es_norm = sha(uzak.replace(b"\r\n", b"\n")) == sha(yerel.replace(b"\r\n", b"\n"))
        kayit = {"dosya": yol, "sha256_github": sha(uzak), "sha256_kurulu": sha(yerel),
                 "eslesti": es, "eslesti_satir_sonu_normalize": es_norm}
        if not es_norm and yol == "recbole/trainer/trainer.py":
            # BILINEN FARK (2026-10-09 olculdu): GitHub tag'inde ALSTrainer sinifi var, PyPI wheel'inde yok.
            # Tag icerigi o blok cikarilinca wheel'le bayt-bayt esitse fark yalniz ALS modelini etkiler.
            t = uzak.decode("utf-8").split("\n")
            bas = next(i for i, s in enumerate(t) if s.startswith("class ALSTrainer("))
            son = next(i for i in range(bas + 1, len(t)) if t[i].startswith("class "))
            kirpik = "\n".join(t[:bas] + t[son:]).encode("utf-8")
            kayit["bilinen_fark"] = ("GitHub tag'inde ALSTrainer sinifi (satir %d-%d) var, wheel'de yok; "
                                     "blok cikarilinca bayt-bayt esit: %s. BPR/ItemKNN/NeuMF/LightGCN "
                                     "(Trainer/TraditionalTrainer) kod yolunu etkilemez." % (bas + 1, son, sha(kirpik) == sha(yerel)))
            es_norm = sha(kirpik) == sha(yerel)
            kayit["eslesti_bilinen_fark_disinda"] = es_norm
        gh.append(kayit)
        if not es_norm:
            hata.append(f"GitHub tag farki: {yol}")
    out["github_tag"] = {"commit": COMMIT, "dosya_sayisi": len(gh),
                         "bayt_bayt_esit": sum(g["eslesti"] for g in gh),
                         "normalize_esit": sum(g["eslesti_satir_sonu_normalize"] for g in gh),
                         "bilinen_fark_disinda_esit": sum(g.get("eslesti_bilinen_fark_disinda", g["eslesti_satir_sonu_normalize"]) for g in gh),
                         "dosyalar": gh}
    out["hata"] = hata
    out["karar"] = "ESIT" if not hata else "FARK VAR"
    (RAKIP / "rakip_butunluk.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "github_tag"}, ensure_ascii=False, indent=1)[:3000])
    print(f"github_tag: {out['github_tag']['bayt_bayt_esit']}/{len(gh)} bayt-bayt, "
          f"{out['github_tag']['normalize_esit']}/{len(gh)} normalize esit, "
          f"{out['github_tag']['bilinen_fark_disinda_esit']}/{len(gh)} bilinen fark disinda esit")
    for g in gh:
        if "bilinen_fark" in g:
            print("BILINEN FARK:", g["dosya"], "-", g["bilinen_fark"])
    print("KARAR:", out["karar"])
    return 0 if not hata else 1


if __name__ == "__main__":
    sys.exit(main())
