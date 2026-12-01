# -*- coding: utf-8 -*-
"""K2 / V3-V5: RecBole VARSAYILAN config ile ML-100K split, dagilim ve sizinti denetimi.

Calistirma (Git Bash, once scripts/veri_hazirla.py):
  PYTHONIOENCODING=utf-8 python -I -X utf8 scripts/veri_denetim.py

- run_recbole ile ayni sira: Config -> init_seed(seed, reproducibility) -> create_dataset
  -> data_preparation. Ana config override YOK (yalniz data_path; ml-100k icin RecBole 1.2.1
  bunu yok sayar, bkz. veri_hazirla.json).
- Olcum amacli ek konfigurasyonlar (yalniz istatistik): seed 2021-2024, order=TO,
  order=TO+group_by=none (global zamansal), farkli modeller (BPR/LightGCN/ItemKNN/NeuMF).
- Test kumesine yalniz SAYIM/istatistik amacli bakilir; model egitimi yok.
- Ciktilar: data/data_manifest.json (veri_hazirla.json ile birlesik), data/splits/*.json

K3+ kosumlari icin split dogrulamasi:
  from veri_denetim import parmak_izi
  assert parmak_izi(dataset, train_data, valid_data, test_data) == <data/splits/...json "parmak_izi">
"""
import hashlib
import json
import logging
import os
import sys
import time
from pathlib import Path

import numpy as np

WS = Path(__file__).resolve().parents[1]
DATA = WS / "data"
SPLITS = DATA / "splits"
SEEDS = [2020, 2021, 2022, 2023, 2024]

logging.getLogger().setLevel(logging.ERROR)


def _part_pairs(dataset, dl):
    ds = dl._dataset
    u = dataset.id2token(dataset.uid_field, ds.inter_feat[dataset.uid_field].numpy())
    i = dataset.id2token(dataset.iid_field, ds.inter_feat[dataset.iid_field].numpy())
    return [(int(a), int(b)) for a, b in zip(u, i)]


def parmak_izi(dataset, train_data, valid_data, test_data):
    """Her bolumun siralanmis (user_token,item_token) listesinin sha256'si."""
    out = {}
    for name, dl in (("train", train_data), ("valid", valid_data), ("test", test_data)):
        pairs = sorted(_part_pairs(dataset, dl))
        out[name] = hashlib.sha256("\n".join(f"{u}\t{i}" for u, i in pairs).encode()).hexdigest()
    return out


def build(model="BPR", extra=None):
    from recbole.config import Config
    from recbole.data import create_dataset, data_preparation
    from recbole.utils import init_seed

    cd = {"data_path": str(DATA)}
    if extra:
        cd.update(extra)
    config = Config(model=model, dataset="ml-100k", config_dict=cd)
    init_seed(config["seed"], config["reproducibility"])
    dataset = create_dataset(config)
    train, valid, test = data_preparation(config, dataset)
    parts = {n: _part_pairs(dataset, dl) for n, dl in (("train", train), ("valid", valid),
                                                       ("test", test))}
    return config, dataset, parts, parmak_izi(dataset, train, valid, test)


def raw_ts():
    ts = {}
    with open(DATA / "ml-100k" / "ml-100k.inter", encoding="utf-8") as f:
        f.readline()
        for line in f:
            u, i, r, t = line.rstrip("\n").split("\t")
            ts[(int(u), int(i))] = int(float(t))
    return ts


def q(a):
    a = np.asarray(a)
    return {"min": int(a.min()), "p25": float(np.percentile(a, 25)), "medyan": float(np.median(a)),
            "ortalama": round(float(a.mean()), 2), "p75": float(np.percentile(a, 75)),
            "max": int(a.max())}


def gini(x):
    x = np.sort(np.asarray(x, dtype=float))
    n = len(x)
    return float((2 * np.arange(1, n + 1) - n - 1).dot(x) / (n * x.sum()))


def distributions(ts):
    users, items = {}, {}
    for (u, i) in ts:
        users[u] = users.get(u, 0) + 1
        items[i] = items.get(i, 0) + 1
    uc = np.array(list(users.values()))
    ic = np.sort(np.array(list(items.values())))[::-1]
    n_int = int(ic.sum())
    cum = np.cumsum(ic) / n_int
    nU, nI = len(users), len(items)

    def top_share(frac):
        k = max(1, int(round(frac * nI)))
        return round(float(ic[:k].sum() / n_int), 4)

    return {
        "kullanici": nU, "oge": nI, "etkilesim": n_int,
        "yogunluk": round(n_int / (nU * nI), 6), "seyreklik": round(1 - n_int / (nU * nI), 6),
        "kullanici_basina_etkilesim": q(uc),
        "oge_populerligi": q(ic),
        "oge_sayisi_etkilesim_1": int((ic == 1).sum()),
        "oge_sayisi_etkilesim_lt5": int((ic < 5).sum()),
        "oge_sayisi_etkilesim_lt10": int((ic < 10).sum()),
        "oge_sayisi_etkilesim_lt20": int((ic < 20).sum()),
        "en_populer_%1_oge_payi": top_share(0.01),
        "en_populer_%10_oge_payi": top_share(0.10),
        "en_populer_%20_oge_payi": top_share(0.20),
        "etkilesimlerin_%50si_icin_gereken_oge": int(np.searchsorted(cum, 0.5) + 1),
        "etkilesimlerin_%80i_icin_gereken_oge": int(np.searchsorted(cum, 0.8) + 1),
        "oge_populerligi_gini": round(gini(ic), 4),
        "kullanici_aktivitesi_gini": round(gini(uc), 4),
    }


def part_stats(parts):
    tr_items = {i for _, i in parts["train"]}
    tr_users = {u for u, _ in parts["train"]}
    out = {}
    for n, p in parts.items():
        out[n] = {"etkilesim": len(p), "kullanici": len({u for u, _ in p}),
                  "oge": len({i for _, i in p})}
        if n != "train":
            out[n]["trainde_olmayan_oge_etkilesimi"] = sum(1 for _, i in p if i not in tr_items)
            out[n]["trainde_olmayan_kullanici"] = len({u for u, _ in p} - tr_users)
    tot = sum(len(p) for p in parts.values())
    for n in parts:
        out[n]["oran"] = round(len(parts[n]) / tot, 4)
    return out


def leakage(parts, ts):
    S = {n: set(p) for n, p in parts.items()}
    res = {"cift_cakisma": {"train∩valid": len(S["train"] & S["valid"]),
                            "train∩test": len(S["train"] & S["test"]),
                            "valid∩test": len(S["valid"] & S["test"]),
                            "uclu": len(S["train"] & S["valid"] & S["test"])}}
    tr_max, tr_min = {}, {}
    for u, i in parts["train"]:
        t = ts[(u, i)]
        tr_max[u] = max(tr_max.get(u, t), t)
        tr_min[u] = min(tr_min.get(u, t), t)
    gmax_train = max(ts[p] for p in parts["train"])

    def per_eval(name, ref_max):
        p = parts[name]
        before = [x for x in p if x[0] in ref_max and ts[x] < ref_max[x[0]]]
        equal = [x for x in p if x[0] in ref_max and ts[x] == ref_max[x[0]]]
        return {"n": len(p),
                "kullanicinin_son_train_etkilesiminden_ONCE": len(before),
                "oran_once": round(len(before) / len(p), 4),
                "esit_zaman_damgasi": len(equal),
                "etkilenen_kullanici": len({u for u, _ in before}),
                "global_son_train_zamanindan_once": sum(1 for x in p if ts[x] < gmax_train),
                "oran_global_once": round(sum(1 for x in p if ts[x] < gmax_train) / len(p), 4)}

    res["test_vs_train"] = per_eval("test", tr_max)
    res["valid_vs_train"] = per_eval("valid", tr_max)
    # test etkilesimlerinden sonra gelen train etkilesimleri (train "gelecegi gorur")
    te_min = {}
    for u, i in parts["test"]:
        t = ts[(u, i)]
        te_min[u] = min(te_min.get(u, t), t)
    fut = [x for x in parts["train"] if x[0] in te_min and ts[x] > te_min[x[0]]]
    res["train_kullanicinin_ilk_test_etkilesiminden_SONRA"] = len(fut)
    res["oran_train_gelecek"] = round(len(fut) / len(parts["train"]), 4)
    nusers = len(te_min)
    users_leak = {u for u, _ in parts["test"] if ts[(u, _)] < tr_max.get(u, -1)}
    res["test_kullanicisi"] = nusers
    res["en_az_bir_gecmis_test_etkilesimi_olan_kullanici"] = len(users_leak)
    return res


def ties_per_user(ts):
    by = {}
    for (u, i), t in ts.items():
        by.setdefault(u, []).append(t)
    dup = sum(len(v) - len(set(v)) for v in by.values())
    return {"ayni_kullanici_ayni_saniye_fazla_etkilesim": int(dup),
            "bu_durumdaki_kullanici": sum(1 for v in by.values() if len(v) != len(set(v)))}


def save_split(name, config, parts, fp, extra_meta=None):
    SPLITS.mkdir(parents=True, exist_ok=True)
    meta = {"veri": "ml-100k", "recbole": "1.2.1", "seed": config["seed"],
            "reproducibility": config["reproducibility"], "eval_args": dict(config["eval_args"]),
            "not": "RecBole split'i her kosumda Config+init_seed ile icsel uretir; bu dosya o "
                   "split'in kaydi ve parmak izidir. Kosumlar parmak_izi() ile esitligi dogrular."}
    if extra_meta:
        meta.update(extra_meta)
    obj = {"meta": meta, "parmak_izi": fp, **{k: v for k, v in parts.items()}}
    (SPLITS / f"{name}.json").write_text(json.dumps(obj), encoding="utf-8")


def jacc(a, b):
    a, b = set(a), set(b)
    return round(len(a & b) / len(a | b), 4)


def main():
    t0 = time.time()
    ts = raw_ts()
    out = {}

    # --- 1. ana: varsayilan config (override yok) ---
    cfg, ds, parts, fp = build("BPR")
    ea = cfg["eval_args"]
    out["varsayilan_config"] = {
        "komut": "Config(model='BPR', dataset='ml-100k', config_dict={'data_path': WS/data}); "
                 "init_seed(2020, True); create_dataset; data_preparation",
        "eval_args": {k: ea[k] for k in ("split", "order", "group_by", "mode")},
        "seed": cfg["seed"], "reproducibility": cfg["reproducibility"],
        "metrics": cfg["metrics"], "topk": cfg["topk"], "valid_metric": cfg["valid_metric"],
        "load_col": cfg["load_col"], "rm_dup_inter": cfg["rm_dup_inter"],
        "val_interval": cfg["val_interval"], "threshold": cfg["threshold"],
        "user_inter_num_interval": cfg["user_inter_num_interval"],
        "item_inter_num_interval": cfg["item_inter_num_interval"],
        "filter_inter_by_user_or_item": cfg["filter_inter_by_user_or_item"],
        "normalize_all": cfg["normalize_all"],
        "data_path_cozulen": str(Path(cfg["data_path"]).resolve()),
    }
    out["recbole_dataset"] = {
        "user_num_PAD_dahil": int(ds.user_num), "item_num_PAD_dahil": int(ds.item_num),
        "inter_num": int(ds.inter_num), "sparsity_recbole_PAD_dahil": round(float(ds.sparsity), 6),
        "user_id_0_tokeni": str(ds.id2token(ds.uid_field, 0)),
        "item_id_0_tokeni": str(ds.id2token(ds.iid_field, 0)),
        "avg_actions_of_users": round(float(ds.avg_actions_of_users), 4),
        "avg_actions_of_items": round(float(ds.avg_actions_of_items), 4),
    }
    out["dagilim_filtre_sonrasi"] = distributions(ts)
    out["zaman_esitlikleri"] = ties_per_user(ts)
    # RecBole normalize_all=True: timestamp min-max -> [0,1], build() sirasinda torch.FloatTensor
    # (float32) -> 1 sn farkli damgalar cakisabilir; TO siralamasinda kararli sort dosya sirasina duser
    import torch
    raw = np.array(list(ts.values()))
    nrm = (raw - raw.min()) / (raw.max() - raw.min())
    out["zaman_float32_cozunurluk"] = {
        "tekil_ham_timestamp": int(len(np.unique(raw))),
        "tekil_float32_normalize": int(len(np.unique(torch.tensor(nrm).float().numpy()))),
    }
    out["split_RO_seed2020"] = part_stats(parts)
    out["sizinti_RO_seed2020"] = leakage(parts, ts)
    save_split("ml-100k_RS811_RO_user_seed2020", cfg, parts, fp)
    ro = {2020: (parts, fp)}

    # --- 2. ayni seed tekrar (surec-ici determinizm) ---
    _, _, parts_b, fp_b = build("BPR")
    out["determinizm_ayni_seed_tekrar"] = {"parmak_izi_esit": fp_b == fp}

    # --- 3. seed -> split bagimliligi ---
    seed_rows = []
    for s in SEEDS[1:]:
        c, _, p, f = build("BPR", {"seed": s})
        ro[s] = (p, f)
        save_split(f"ml-100k_RS811_RO_user_seed{s}", c, p, f,
                   {"uyari": "olcum amacli; seed override edildi"})
    for s in SEEDS:
        p, f = ro[s]
        lk = leakage(p, ts)
        seed_rows.append({"seed": s, "parmak_izi_test": f["test"][:16],
                          "esit_2020_ile": f == fp,
                          "test_jaccard_2020": jacc(p["test"], parts["test"]),
                          "valid_jaccard_2020": jacc(p["valid"], parts["valid"]),
                          "train_jaccard_2020": jacc(p["train"], parts["train"]),
                          "boyutlar": [len(p["train"]), len(p["valid"]), len(p["test"])],
                          "test_once_orani": lk["test_vs_train"]["oran_once"],
                          "trainde_olmayan_oge_test": part_stats(p)["test"]["trainde_olmayan_oge_etkilesimi"]})
    out["seed_split_bagimliligi_RO"] = seed_rows
    jt = [jacc(ro[a][0]["test"], ro[b][0]["test"]) for ai, a in enumerate(SEEDS)
          for b in SEEDS[ai + 1:]]
    out["seed_ciftleri_test_jaccard"] = {"min": min(jt), "max": max(jt),
                                         "ortalama": round(float(np.mean(jt)), 4)}

    # --- 4. model -> split bagimliligi (seed 2020) ---
    mrows = {}
    for m in ["BPR", "LightGCN", "ItemKNN", "NeuMF"]:
        _, _, _, f = build(m)
        mrows[m] = (f == fp)
    out["model_split_bagimsizligi_seed2020"] = mrows

    # --- 5. zamansal (TO) karsilastirma ---
    c_to, _, p_to, f_to = build("BPR", {"eval_args": {"split": {"RS": [0.8, 0.1, 0.1]},
                                                      "group_by": "user", "order": "TO",
                                                      "mode": "full"}})
    save_split("ml-100k_RS811_TO_user", c_to, p_to, f_to, {"uyari": "duyarlilik analizi icin"})
    _, _, _, f_to2 = build("BPR", {"seed": 2021, "eval_args": {"split": {"RS": [0.8, 0.1, 0.1]},
                                                               "group_by": "user", "order": "TO",
                                                               "mode": "full"}})
    out["split_TO_user"] = part_stats(p_to)
    out["sizinti_TO_user"] = leakage(p_to, ts)
    out["TO_seed_bagimsiz"] = f_to == f_to2
    out["TO_ile_RO2020_test_jaccard"] = jacc(p_to["test"], parts["test"])

    c_g, _, p_g, f_g = build("BPR", {"eval_args": {"split": {"RS": [0.8, 0.1, 0.1]},
                                                   "group_by": "none", "order": "TO",
                                                   "mode": "full"}})
    out["split_TO_global"] = part_stats(p_g)
    out["sizinti_TO_global"] = leakage(p_g, ts)
    g_tr = [ts[x] for x in p_g["train"]]
    g_te = [ts[x] for x in p_g["test"]]
    out["split_TO_global"]["train_son_utc"] = time.strftime("%Y-%m-%d %H:%M", time.gmtime(max(g_tr)))
    out["split_TO_global"]["test_ilk_utc"] = time.strftime("%Y-%m-%d %H:%M", time.gmtime(min(g_te)))

    out["sure_sn"] = round(time.time() - t0, 1)
    prep = json.loads((DATA / "veri_hazirla.json").read_text(encoding="utf-8"))
    manifest = {"veri_hazirla": prep, "veri_denetim": out}
    (DATA / "data_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2),
                                            encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    os.chdir(DATA)  # RecBole'un goreli yazimlari (varsa) WS/data altinda kalsin
    main()
