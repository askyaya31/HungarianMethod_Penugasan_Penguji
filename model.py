import csv, io, re, os
from collections import Counter
import numpy as np
import pandas as pd

BIG_M = 1e6

KEDEKATAN = {
    "Artificial Intelligence": {
        "Artificial Intelligence": 1.0,
        "Intelligence Systems and Humanized Computing": 0.5},
    "Computational Science": {
        "Computational Science": 1.0, "Artificial Intelligence": 0.5,
        "Intelligence Systems and Humanized Computing": 0.25},
    "Information and Data Security": {
        "Information and Data Security": 1.0,
        "Data, Information, and Knowledge Engineering": 0.5},
    "Information System": {
        "Information System": 1.0,
        "Data, Information, and Knowledge Engineering": 0.5},
    "Network & Distributed System": {
        "Network & Distributed System": 1.0,
        "Information and Data Security": 0.5},
}


def _read_kapasitas(path):
    out = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    for r in rows[1:]:
        inner = next(csv.reader(io.StringIO(r[0])))
        out.append({"id_dosen": int(inner[0]), "nama_dosen": inner[1],
                    "kap_total": int(inner[2]), "kap_hari": int(inner[3])})
    return pd.DataFrame(out)


def load_data(folder):
    p = lambda f: os.path.join(folder, f)
    dosen = pd.read_csv(p("lecturers_clean.csv"))
    kap = _read_kapasitas(p("kapasitas_dosen.csv"))
    mhs = pd.read_csv(p("data_tugas_akhir_mahasiswa.csv")).rename(
        columns={"id_dosen": "id_pembimbing"})
    klas = pd.read_csv(p("klasifikasi_keahlian_dosen.csv"))
    avail = pd.read_csv(p("ketersediaan_dosen.csv"))
    avail["id_dosen"] = avail.id_dosen.astype(int)
    avail = avail[avail.ketersediaan == 1].copy()
    avail["slot"] = list(zip(avail.tanggal, avail.slot_id))
    cnt = {}
    for _, r in klas.iterrows():
        txt = re.sub(r"\(.*?\)", "", r.kategori)
        for c in txt.split(";"):
            c = c.strip()
            if c:
                cnt.setdefault(int(r.id_dosen), Counter())[c] += 1
    slots = {i: set(g.slot) for i, g in avail.groupby("id_dosen")}
    slot_info = (avail[["tanggal", "slot_id", "jam_mulai", "jam_selesai", "hari"]]
                 .drop_duplicates().sort_values(["tanggal", "slot_id"]))
    return dict(dosen=dosen.set_index("id_dosen"), kap=kap.set_index("id_dosen"),
                mhs=mhs, bukti=cnt, slots=slots, slot_info=slot_info)


def skor_keahlian(D):
    ids = list(D["dosen"].index)
    E = np.zeros((len(D["mhs"]), len(ids)))
    for s, pem in enumerate(D["mhs"].peminatan):
        w = KEDEKATAN[pem]
        raw = np.array([sum(w.get(c, 0) * n for c, n in D["bukti"].get(i, {}).items())
                        for i in ids])
        E[s] = raw / raw.max() if raw.max() > 0 else raw
    return E


def skor_waktu(D, wajib_pembimbing=True):
    ids = list(D["dosen"].index)
    ov = np.zeros((len(D["mhs"]), len(ids)))
    for s, pb in enumerate(D["mhs"].id_pembimbing):
        for j, i in enumerate(ids):
            a = D["slots"][i]
            ov[s, j] = len(a & D["slots"][pb]) if wajib_pembimbing else len(a)
    rng = ov.max() - ov.min()
    T = (ov - ov.min()) / rng if rng > 0 else np.ones_like(ov)
    return T, ov


def bangun_matriks_biaya(D, alpha=0.7, wajib_pembimbing=True):
    ids = list(D["dosen"].index)
    E = skor_keahlian(D)
    T, ov = skor_waktu(D, wajib_pembimbing)
    base = alpha * (1 - E) + (1 - alpha) * (1 - T)
    base[ov == 0] = BIG_M
    for s, pb in enumerate(D["mhs"].id_pembimbing):
        base[s, ids.index(pb)] = BIG_M
    kolom = [(i, k) for i in ids for k in range(int(D["kap"].loc[i, "kap_total"]))]
    n_m, n_k = base.shape[0], len(kolom)
    if n_m > n_k:
        raise ValueError("Kapasitas dosen kurang dari jumlah mahasiswa.")
    C = np.zeros((n_k, n_k))
    for j, (i, _) in enumerate(kolom):
        C[:n_m, j] = base[:, ids.index(i)]
    return C, kolom, dict(E=E, T=T, overlap=ov, base=base, ids=ids, n_mhs=n_m)