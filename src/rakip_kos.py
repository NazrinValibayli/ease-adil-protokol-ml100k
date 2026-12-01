# -*- coding: utf-8 -*-
"""K3 METRIK KOPRUSU — RecBole 1.2.1 (rakip) koşucusu. Rakip koduna DOKUNMAZ (site-packages okunur).

run_recbole KULLANILMAZ (test kumesini degerlendirir). run_recbole ile AYNI SIRA elle cagrilir:
  Config -> init_seed -> init_logger -> create_dataset -> data_preparation -> init_seed -> model
  -> get_flops (RNG/log esdegerligi icin) -> Trainer.fit(train, valid, saved=True)
Test kumesi varsayilan olarak DEGERLENDIRILMEZ (ilke 5, K5'e kadar kilitli). Yalniz split parmak izi
(sirali (user,item) ciftlerinin sha256'si) icin test bolumunun KIMLIKLERI hash'lenir; skor hesaplanmaz.

Kullanim (Git Bash):
  PY=python
  $PY WS/scripts/rakip_kos.py --model BPR --config replikasyon.yaml --seed 2020 --run-dir <RUN_DIR> \
      [--set epochs=20 --set learning_rate=0.002] [--params-json <en_iyi.json>] [--cihaz cpu] [--test-kilidi-ac]

Ciktilar (hepsi RUN_DIR altinda; WS disina hicbir sey yazilmaz — cwd=RUN_DIR):
  metrics.json          duz sozluk (deney-sozlesmesi "Standart kosum sozlesmesi"): valid_recall@10,
                        valid_ndcg@10, valid_mrr@10, valid_hit@10, valid_precision@10, best_epoch,
                        egitim_sure_sn, n_param, split_parmak_izi, recbole_surum, seed, model, cihaz, alt_grup
                        (test_ anahtari YALNIZ --test-kilidi-ac ile; K5)
  progress.json         son durum {"adim","epoch","loss","valid_recall@10",...} — kosum.py --kural canli denetimi
  progress.jsonl        epoch basina tum gecmis (ogrenme egrisi)
  per_user_valid.csv    user_id,n_train,n_valid,recall@10,ndcg@10,hit@10,mrr@10,precision@10 (en iyi model)
  preds_valid_top10.csv user_id,rank,item_id,score,hit,item_train_pop (K3.5 populerlik kirilimi)
  split_parmak_izi.json train/valid/test sha256 + data/splits kaydi ile karsilastirma
  config_cozulmus.yaml  {RUN_DIR} yerine konmus konfig; recbole_config.txt RecBole'un nihai konfigi
  saved/<Model>-*.pth   en iyi checkpoint; log/ ve log_tensorboard/ RecBole loglari
K4 eki (2026-10-10): scipy_dok_uyum() — RecBole 1.2.1 cizge modellerinin (LightGCN vb.) cagirdigi, scipy>=1.12'de
  kaldirilmis dok_matrix._update'i scipy<=1.11 semantigiyle (dict.update) geri ekler; yalniz eksikse, rakip
  dosyasi degismez. Cagrilirsa metrics.json 'uyum_yamasi' alani yazilir. BPR/ItemKNN/NeuMF etkilenmez
  (BPR s2020 epochs=20: K3 kosumuyla bit-bit ayni, varyantlar/lightgcn-varsayilan/README.md).
K4b eki (2026-10-10): kod fonksiyonlara bolundu (params_json_oku, override_kur, konfig_olustur, veri_kur,
  egit_ve_kopru) — cagri sirasi DEGISMEDI; scripts/arama_kos.py bunlari import eder (veri bir kez kurulur).
  --params-json <en_iyi.json>: parametreler --set gibi (JSON tipleriyle) uygulanir; yalniz bu bayrakla
  metrics.json'a params_json/params_sha256/arama_deneme_sayisi/arama_seed/arama_run_id eklenir.
  Regresyon: BPR s2020 epochs=5 once/sonra bit-bit ayni (varyantlar/bpr-ayarli/README.md).
Cikis kodlari: 0 tamam · 3 split parmak izi data_manifest kaydiyla UYUSMUYOR · 4 kopru metrik tutarsizligi
              · 97 istenen cihaz yok (sessiz CPU dususu yok)
"""
import argparse
import csv
import hashlib
import json
import logging
import os
import platform
import sys
import time
from datetime import datetime
from pathlib import Path

sys.dont_write_bytecode = True
WS = Path(__file__).resolve().parents[1]
CONFIGS = WS / "configs"
SPLITS = WS / "data" / "splits"
K = 10
METRIKLER = ("recall", "mrr", "ndcg", "hit", "precision")


def atomik_json(yol: Path, veri, zorunlu=True):
    # Windows: hedef o an başka süreçte (kosum.py kalp atışı okuyucusu, Defender) açıksa os.replace
    # WinError 5 verir (2026-10-09, baseline_s2022 rc=1). Kısa yeniden deneme; zorunlu=False ise
    # (progress.json) son denemede de olmazsa yazım atlanır, eğitim ölmez.
    tmp = yol.with_suffix(yol.suffix + ".tmp")
    tmp.write_text(json.dumps(veri, ensure_ascii=False, indent=2), encoding="utf-8")
    for deneme in range(20):
        try:
            os.replace(tmp, yol)
            return
        except PermissionError:
            time.sleep(0.05 * (deneme + 1))
    if zorunlu:
        os.replace(tmp, yol)


UYUM_KULLANILDI = []  # metrics.json "uyum_yamasi": koşum sırasında GERÇEKTEN çağrılan uyum katmanları


def scipy_dok_uyum():
    """K4 (2026-10-10, deney-yurutucu): RecBole 1.2.1 LightGCN/NGCF/GCMC/NCL/SpectralCF.get_norm_adj_mat
    `scipy.sparse.dok_matrix._update(dict)` çağırır. Bu özel metod scipy>=1.12'de kaldırıldı (env: scipy 1.17.1
    → AttributeError). scipy<=1.11'deki tanım: `def _update(self, data): return dict.update(self, data)`;
    1.12+ dok verisi `self._dict`'te tutulur. Burada YALNIZ eksikse aynı semantikle geri eklenir (rakip
    dosyası değişmez). BPR/ItemKNN/NeuMF bu metodu çağırmaz → davranışları değişmez. Çağrılırsa
    metrics.json 'uyum_yamasi' alanına yazılır."""
    import scipy
    import scipy.sparse as sp
    if hasattr(sp.dok_matrix, "_update"):
        return

    def _update(self, data):
        if "dok_matrix._update" not in UYUM_KULLANILDI:
            UYUM_KULLANILDI.append("dok_matrix._update")
        self._dict.update(data)

    _update.__doc__ = f"rakip_kos.py uyum katmanı (scipy {scipy.__version__}; <=1.11 dict.update eşdeğeri)"
    sp.dok_matrix._update = _update


def deger_coz(s):
    import yaml
    try:
        return yaml.safe_load(s)
    except Exception:
        return s


def cpu_adi():
    try:
        import subprocess
        if platform.system() == "Windows":
            r = subprocess.run(["powershell", "-NoProfile", "-Command",
                                "(Get-CimInstance Win32_Processor).Name"], capture_output=True, text=True, timeout=20)
            if r.stdout.strip():
                return r.stdout.strip().splitlines()[0].strip()
    except Exception:
        pass
    return platform.processor() or "cpu"


# ───────────────────────── K4b: --params-json ─────────────────────────
def params_json_oku(yol):
    """en_iyi.json (scripts/arama_kos.py) ya da düz {anahtar: değer} sözlüğü okur.
    Değerler JSON tipleriyle (float/int/list) aynen override'a girer (YAML çözümü yapılmaz: PyYAML
    '1e-05'i metin okur). Dönüş: (parametreler, meta); meta metrics.json'a YALNIZ bu bayrakla yazılır."""
    yol = Path(yol).resolve()
    ham = yol.read_bytes()
    j = json.loads(ham.decode("utf-8"))
    prm = j["parametreler"] if isinstance(j, dict) and "parametreler" in j else j
    if not isinstance(prm, dict) or not prm:
        raise SystemExit(f"HATA: --params-json {yol}: parametre sözlüğü yok/boş")
    if "seed" in prm:
        raise SystemExit("HATA: --params-json 'seed' içeremez (seed --seed ile verilir)")
    meta = {"params_json": yol.as_posix(), "params_sha256": hashlib.sha256(ham).hexdigest()[:16]}
    if isinstance(j, dict):
        if isinstance(j.get("gerceklesen_deneme"), (int, float)):
            meta["arama_deneme_sayisi"] = int(j["gerceklesen_deneme"])
        if isinstance(j.get("arama_seed"), (int, float)):
            meta["arama_seed"] = int(j["arama_seed"])
        if j.get("arama_run_id"):
            meta["arama_run_id"] = str(j["arama_run_id"])
    return dict(prm), meta


def override_kur(set_listesi, params=None):
    """--params-json parametreleri önce, --set sonra. Aynı anahtar ikisinde FARKLI değerle verilirse HATA
    (sessiz öncelik yok). params=None iken sonuç K3'teki override sözlüğüyle aynıdır."""
    override = {}
    for k_, v_ in (params or {}).items():
        override[k_] = v_
    for kv in set_listesi:
        k_, v_ = kv.split("=", 1)
        k_, v_ = k_.strip(), deger_coz(v_)
        if params and k_ in params and params[k_] != v_:
            raise SystemExit(f"HATA: '{k_}' hem --params-json ({params[k_]!r}) hem --set ({v_!r}) ile verildi")
        override[k_] = v_
    if "seed" in override:
        raise SystemExit("HATA: seed --seed ile verilir, --set ile degil")
    return override


# ───────────────────────── koşum adımları (arama_kos.py de kullanır) ─────────────────────────
def cfg_yolu(config):
    cfg_yol = Path(config)
    if not cfg_yol.is_absolute():
        cfg_yol = CONFIGS / cfg_yol
    return cfg_yol


def konfig_olustur(model, dataset_ad, cfg_yol, seed, rd, override, use_gpu=False):
    """{RUN_DIR} çözülmüş konfig kopyasını rd'ye yazar, RecBole Config'i kurar (RNG'ye dokunmaz)."""
    from recbole.config import Config
    cfg_txt = cfg_yol.read_text(encoding="utf-8").replace("{RUN_DIR}", rd.as_posix())
    cozulmus = rd / "config_cozulmus.yaml"
    cozulmus.write_text(cfg_txt, encoding="utf-8")
    config_dict = dict(override)
    config_dict["seed"] = seed
    config_dict["use_gpu"] = bool(use_gpu)  # CPU hedefi bilerek (konu.md: hedef B)
    return Config(model=model, dataset=dataset_ad, config_file_list=[str(cozulmus)], config_dict=config_dict)


def veri_kur(config, dataset_ad, seed, rd, split_dogrulama, logger):
    """create_dataset -> data_preparation -> split parmak izi (V3). Dönüş: dict ya da rc (int, 3)."""
    from recbole.data import create_dataset, data_preparation
    from veri_denetim import parmak_izi  # sys.path çağıran tarafından kurulur
    dataset = create_dataset(config)
    logger.info(dataset)
    train_data, valid_data, test_data = data_preparation(config, dataset)

    # --- split parmak izi (V3): data/splits kaydiyla esitlik ---
    pi = parmak_izi(dataset, train_data, valid_data, test_data)
    eo = config["eval_args"]
    split_ad = None
    if eo.get("order") == "RO" and eo.get("group_by") == "user" and eo.get("split") == {"RS": [0.8, 0.1, 0.1]}:
        split_ad = f"{dataset_ad}_RS811_RO_user_seed{seed}.json"
    kayit = None
    if split_ad and (SPLITS / split_ad).exists():
        kayit = json.loads((SPLITS / split_ad).read_text(encoding="utf-8"))["parmak_izi"]
    eslesti = (kayit == pi) if kayit else None
    atomik_json(rd / "split_parmak_izi.json", {"olculen": pi, "kayit_dosyasi": split_ad, "kayit": kayit,
                                               "eslesti": eslesti})
    if eslesti is False:
        print(f"HATA: split parmak izi data/splits/{split_ad} kaydiyla UYUSMUYOR: {pi} != {kayit}")
        return 3
    if eslesti is None and split_dogrulama == "zorunlu":
        print(f"HATA: split kaydi yok ({split_ad}); --split-dogrulama kayit-yoksa-uyar ile gecilebilir")
        return 3
    logger.info(f"split parmak izi: {pi} eslesti={eslesti}")
    return {"dataset": dataset, "train": train_data, "valid": valid_data, "test": test_data,
            "pi": pi, "eslesti": eslesti}


def egit_ve_kopru(config, veri, rd, logger, seed, konfig_adi, override, test_kilidi_ac=False,
                  ilerleme_cb=None):
    """scipy uyumu -> init_seed -> model -> get_flops -> Trainer.fit -> köprü (per-user, top-10, alt grup).
    run_recbole ile AYNI SIRA. Dönüş: (metrics, tutarsiz_listesi). ilerleme_cb(pr): her valid epoch'ta
    çağrılır (arama_kos.py: üst düzey progress.json + deneme süre sınırı); None iken davranış K3 ile aynı."""
    import numpy as np
    import torch
    import recbole
    from recbole.data.transform import construct_transform
    from recbole.utils import get_flops, get_model, get_trainer, init_seed, set_color

    dataset, train_data, valid_data, test_data = veri["dataset"], veri["train"], veri["valid"], veri["test"]
    pi, eslesti = veri["pi"], veri["eslesti"]

    scipy_dok_uyum()  # RNG'ye dokunmaz; yalnız eksik scipy metodunu ekler
    init_seed(config["seed"] + config["local_rank"], config["reproducibility"])
    model = get_model(config["model"])(config, train_data._dataset).to(config["device"])
    logger.info(model)
    transform = construct_transform(config)
    flops = get_flops(model, dataset, config["device"], logger, transform)
    logger.info(set_color("FLOPs", "blue") + f": {flops}")
    n_param = int(sum(pp.numel() for pp in model.parameters()))

    TrainerCls = get_trainer(config["MODEL_TYPE"], config["model"])

    class IzleyiciTrainer(TrainerCls):
        """Rakip Trainer'inin alt sinifi: yalniz gozlem (progress.json, epoch sureleri, en iyi epoch).
        Egitim/degerlendirme mantigi degismez; her metod super()'e delege eder."""

        def __init__(self, *args, **kw):
            super().__init__(*args, **kw)
            self._son_epoch = -1
            self._tren_sn = []
            self._deg_sn = []
            self.en_iyi_epoch = None
            self._en_iyi_skor = None

        def _train_epoch(self, train_data, epoch_idx, *args, **kw):
            t = time.time()
            r = super()._train_epoch(train_data, epoch_idx, *args, **kw)
            self._tren_sn.append(time.time() - t)
            self._son_epoch = epoch_idx
            return r

        def _save_checkpoint(self, epoch, *args, **kw):
            if epoch >= 0:
                self.en_iyi_epoch = epoch
            return super()._save_checkpoint(epoch, *args, **kw)

        def _valid_epoch(self, valid_data, *args, **kw):
            t = time.time()
            skor, sonuc = super()._valid_epoch(valid_data, *args, **kw)
            self._deg_sn.append(time.time() - t)
            ep = self._son_epoch
            loss = self.train_loss_dict.get(ep)
            if self._en_iyi_skor is None or skor >= self._en_iyi_skor:
                self._en_iyi_skor = skor
            pr = {"adim": ep + 1, "epoch": ep, "loss": float(loss) if loss is not None else None,
                  "valid_score": float(skor), "en_iyi_valid_score": float(self._en_iyi_skor),
                  "zaman": datetime.now().isoformat(timespec="seconds")}
            for k_, v_ in sonuc.items():
                pr[f"valid_{k_}"] = float(v_)
            atomik_json(rd / "progress.json", pr, zorunlu=False)
            with open(rd / "progress.jsonl", "a", encoding="utf-8") as f:
                f.write(json.dumps(pr, ensure_ascii=False) + "\n")
            if ilerleme_cb is not None:
                ilerleme_cb(pr)
            return skor, sonuc

    trainer = IzleyiciTrainer(config, model)
    try:
        t0 = time.time()
        best_valid_score, best_valid_result = trainer.fit(train_data, valid_data, saved=True,
                                                         show_progress=config["show_progress"])
        egitim_sure = time.time() - t0
        logger.info(set_color("best valid ", "yellow") + f": {best_valid_result}")

        # --- en iyi modeli yukle, valid'i yeniden degerlendir (kopru tutarlilik kontrolu) ---
        t1 = time.time()
        tekrar = trainer.evaluate(valid_data, load_best_model=True, show_progress=False)

        # --- kullanici bazli valid sonuclari + top-10 (RecBole metrik tanimlariyla) ---
        uid_f, iid_f = dataset.uid_field, dataset.iid_field
        n_user = dataset.user_num
        tr_u = train_data._dataset.inter_feat[uid_f].numpy()
        tr_i = train_data._dataset.inter_feat[iid_f].numpy()
        n_train = np.bincount(tr_u, minlength=n_user)
        item_pop = np.bincount(tr_i, minlength=dataset.item_num)

        def kullanici_bazli(eval_data):
            trainer.model.eval()
            satir, top = [], []
            with torch.no_grad():
                for batched in eval_data:
                    interaction, scores, positive_u, positive_i = trainer._full_sort_batch_eval(batched)
                    uids = interaction[uid_f].cpu().numpy()
                    sc, idx = torch.topk(scores, K, dim=-1)
                    pos = torch.zeros_like(scores, dtype=torch.bool)
                    pos[positive_u, positive_i] = True
                    pos_len = pos.sum(dim=1).cpu().numpy()
                    hits = torch.gather(pos, 1, idx).cpu().numpy().astype(float)
                    idx, sc = idx.cpu().numpy(), sc.cpu().numpy()
                    rank = np.arange(1, K + 1)
                    for r_, u in enumerate(uids):
                        h, pl = hits[r_], int(pos_len[r_])
                        dcg = float((h / np.log2(rank + 1)).sum())
                        idcg = float((1.0 / np.log2(np.arange(1, min(pl, K) + 1) + 1)).sum())
                        ilk = np.flatnonzero(h)
                        satir.append({"user_id": dataset.id2token(uid_f, int(u)), "n_train": int(n_train[u]),
                                      "n_valid": pl, "recall@10": h.sum() / pl, "ndcg@10": dcg / idcg,
                                      "hit@10": float(h.any()), "mrr@10": (1.0 / (ilk[0] + 1)) if len(ilk) else 0.0,
                                      "precision@10": h.sum() / K})
                        for j in range(K):
                            top.append({"user_id": dataset.id2token(uid_f, int(u)), "rank": j + 1,
                                        "item_id": dataset.id2token(iid_f, int(idx[r_, j])),
                                        "score": round(float(sc[r_, j]), 6), "hit": int(h[j]),
                                        "item_train_pop": int(item_pop[idx[r_, j]])})
            return satir, top

        pu, top = kullanici_bazli(valid_data)
        sutun = ["user_id", "n_train", "n_valid", "recall@10", "ndcg@10", "hit@10", "mrr@10", "precision@10"]
        with open(rd / "per_user_valid.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=sutun)
            w.writeheader()
            for s in pu:
                w.writerow({k_: (round(v_, 6) if isinstance(v_, float) else v_) for k_, v_ in s.items()})
        with open(rd / "preds_valid_top10.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["user_id", "rank", "item_id", "score", "hit", "item_train_pop"])
            w.writeheader()
            w.writerows(top)
        deg_sure = time.time() - t1

        # tutarlilik: kopru ortalamasi == RecBole (4 basamak yuvarlamasi) == fit'in best_valid_result'u
        kopru = {m: float(np.mean([s[f"{m}@10"] for s in pu])) for m in METRIKLER}
        tutarsiz = []
        for m in METRIKLER:
            rb = float(tekrar[f"{m}@10"]); bv = float(best_valid_result[f"{m}@10"])
            if abs(kopru[m] - rb) > 6e-5 or abs(rb - bv) > 1e-9:
                tutarsiz.append(f"{m}: kopru {kopru[m]:.6f} / evaluate {rb} / best_valid {bv}")

        # --- alt grup: kullanici aktivitesi (n_train) tersilleri ---
        nt = np.array([s["n_train"] for s in pu]); rc_ = np.array([s["recall@10"] for s in pu])
        q1, q2 = np.quantile(nt, [1 / 3, 2 / 3])
        alt_grup = {
            "valid_recall@10_aktivite_dusuk": round(float(rc_[nt <= q1].mean()), 6),
            "valid_recall@10_aktivite_orta": round(float(rc_[(nt > q1) & (nt <= q2)].mean()), 6),
            "valid_recall@10_aktivite_yuksek": round(float(rc_[nt > q2].mean()), 6),
            "aktivite_esik1_n_train": float(q1),
            "aktivite_esik2_n_train": float(q2),
        }

        cihaz = (f"cuda:{torch.cuda.current_device()} / {torch.cuda.get_device_name()}" if config["device"].type == "cuda"
                 else f"cpu / {cpu_adi()} / torch {torch.__version__} / {torch.get_num_threads()} thread")
        metrics = {f"valid_{m}@10": float(best_valid_result[f"{m}@10"]) for m in ("recall", "ndcg", "mrr", "hit", "precision")}
        metrics.update({
            "valid_score": float(best_valid_score),
            "valid_metric": config["valid_metric"],
            "best_epoch": int(trainer.en_iyi_epoch) if trainer.en_iyi_epoch is not None else -1,
            "epoch_sayisi": int(trainer._son_epoch + 1),
            "egitim_sure_sn": round(egitim_sure, 2),
            "epoch_tren_ort_sn": round(float(np.mean(trainer._tren_sn)), 4) if trainer._tren_sn else None,
            "epoch_deger_ort_sn": round(float(np.mean(trainer._deg_sn)), 4) if trainer._deg_sn else None,
            "n_train_batch": len(train_data),
            "n_param": n_param,
            "param_sayisi": n_param,
            "split_parmak_izi": "|".join(pi[k_][:12] for k_ in ("train", "valid", "test")),
            "split_eslesti": 1 if eslesti else 0,
            "recbole_surum": recbole.__version__,
            "seed": seed,
            "model": config["model"],
            "konfig": konfig_adi,
            "override": json.dumps(override, ensure_ascii=False) if override else "",
            "cihaz": cihaz,
            "kopru_tutarli": 0 if tutarsiz else 1,
            "alt_grup": alt_grup,
        })
        if UYUM_KULLANILDI:  # yalniz cagrildiysa (BPR/ItemKNN/NeuMF metrics.json'u K3 ile ayni anahtarlari tasir)
            metrics["uyum_yamasi"] = ",".join(UYUM_KULLANILDI)

        if test_kilidi_ac:
            # YALNIZ K5. En iyi model zaten yuklu (load_best_model=True ile tekrar yukle: run_recbole esdegeri).
            logger.info("TEST KILIDI ACIK (--test-kilidi-ac): test kumesi degerlendiriliyor")
            test_result = trainer.evaluate(test_data, load_best_model=True, show_progress=False)
            for m in METRIKLER:
                metrics[f"test_{m}@10"] = float(test_result[f"{m}@10"])
            pt, topt = kullanici_bazli(test_data)
            with open(rd / "per_user_test.csv", "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=sutun)
                w.writeheader()
                w.writerows(pt)
            with open(rd / "preds_test_top10.csv", "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=["user_id", "rank", "item_id", "score", "hit", "item_train_pop"])
                w.writeheader()
                w.writerows(topt)
            metrics["test_kilidi"] = "ACIK"
        else:
            assert not any(k_.startswith("test_") for k_ in metrics), "test_ anahtari kilitliyken yazilamaz"
        metrics["_deg_sure"] = round(deg_sure, 2)
        return metrics, tutarsiz
    finally:
        # süreç-içi tekrar kullanımda (arama_kos.py) tensorboard dosya tutamacı sızmasın
        tb = getattr(trainer, "tensorboard", None)
        if tb is not None:
            try:
                tb.close()
            except Exception:
                pass


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--model", default="BPR")
    p.add_argument("--dataset", default="ml-100k")
    p.add_argument("--config", required=True, help="yaml (scripts/configs/ altinda ad veya mutlak yol)")
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--run-dir", required=True)
    p.add_argument("--set", action="append", default=[], metavar="KEY=VALUE",
                   help="ek override (deger yaml olarak cozulur); her biri metrics.json 'override' kaydina girer")
    p.add_argument("--params-json", default=None,
                   help="K4b: en_iyi.json (arama_kos.py) ya da duz sozluk; parametreler --set gibi uygulanir "
                        "(JSON tipleriyle). metrics.json'a params_json/params_sha256/arama_deneme_sayisi/arama_seed")
    p.add_argument("--cihaz", choices=["cpu", "cuda"], default="cpu",
                   help="cpu: use_gpu=False; cuda: CUDA yoksa rc=97 (sessiz dusus yok)")
    p.add_argument("--test-kilidi-ac", action="store_true",
                   help="YALNIZ K5: test kumesi degerlendirilir ve test_ anahtarlari yazilir")
    p.add_argument("--split-dogrulama", choices=["zorunlu", "kayit-yoksa-uyar"], default="zorunlu")
    a = p.parse_args()

    t_bas = time.time()
    rd = Path(a.run_dir).resolve()
    rd.mkdir(parents=True, exist_ok=True)

    cfg_yol = cfg_yolu(a.config)
    params, params_meta = None, None
    if a.params_json:
        params, params_meta = params_json_oku(a.params_json)
    override = override_kur(a.set, params)

    import torch
    if a.cihaz == "cuda" and not torch.cuda.is_available():
        print("HATA: --cihaz cuda istendi ama CUDA yok (torch %s). Sessiz CPU dususu yapilmaz." % torch.__version__)
        return 97

    # veri_denetim import'u kok logger seviyesini ERROR yapar -> seviyeyi koru
    _lvl = logging.getLogger().level
    sys.path.insert(0, str(WS / "src"))
    import veri_denetim  # noqa: F401,E402
    logging.getLogger().setLevel(_lvl)

    from recbole.utils import init_logger, init_seed

    os.chdir(rd)  # RecBole ./log ve ./log_tensorboard'u cwd'ye yazar -> RUN_DIR
    config = konfig_olustur(a.model, a.dataset, cfg_yol, a.seed, rd, override, use_gpu=(a.cihaz == "cuda"))
    init_seed(config["seed"], config["reproducibility"])
    init_logger(config)
    logger = logging.getLogger()
    logger.info(sys.argv)
    logger.info(config)
    (rd / "recbole_config.txt").write_text(str(config), encoding="utf-8")

    veri = veri_kur(config, a.dataset, a.seed, rd, a.split_dogrulama, logger)
    if isinstance(veri, int):
        return veri
    metrics, tutarsiz = egit_ve_kopru(config, veri, rd, logger, a.seed, cfg_yol.name, override,
                                      test_kilidi_ac=a.test_kilidi_ac)
    deg_sure = metrics.pop("_deg_sure")
    if params_meta:  # yalniz --params-json verildiyse (varsayilan kosumlarin metrics.json anahtarlari degismez)
        metrics.update(params_meta)
    metrics["toplam_sure_sn"] = round(time.time() - t_bas, 2)
    metrics["deger_ek_sure_sn"] = deg_sure
    atomik_json(rd / "metrics.json", metrics)
    print(json.dumps({k_: v_ for k_, v_ in metrics.items() if k_ != "alt_grup"}, ensure_ascii=False))
    if tutarsiz:
        print("HATA: kopru metrikleri RecBole ile tutarsiz: " + "; ".join(tutarsiz))
        return 4
    return 0


if __name__ == "__main__":
    sys.exit(main())
