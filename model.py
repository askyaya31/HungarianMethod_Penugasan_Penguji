"""Pemodelan masalah penugasan Penguji 2 tugas akhir dari dataset kelompok.

Setiap mahasiswa sudah punya Penguji 1 yang tetap (kolom id_dosen pada
data_tugas_akhir_mahasiswa.csv). Model mencari Penguji 2 yang berbeda dari Penguji 1.
"""
import csv, io, re, os
from collections import Counter
import numpy as np
import pandas as pd

BIG_M = 1e6

# Bobot kedekatan bidang: peminatan mahasiswa -> kategori keahlian dosen.
# 1.0 = bidang sama, <1 = bidang serumpun (ASUMSI kelompok, dapat diubah).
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
    """File kapasitas rusak (tiap baris terbungkus kutip) -> parse dua tahap."""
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
        columns={"id_dosen": "id_penguji1"})
    klas = pd.read_csv(p("klasifikasi_keahlian_dosen.csv"))
    avail = pd.read_csv(p("ketersediaan_dosen.csv"))
    avail["id_dosen"] = avail.id_dosen.astype(int)
    avail = avail[avail.ketersediaan == 1].copy()
    avail["slot"] = list(zip(avail.tanggal, avail.slot_id))
    cnt = {}
    for _, r in klas.iterrows():
        txt = re.sub(r"\(.*?\)", "", r.kategori)      # buang "(sementara; ...)"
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
    """E[mhs, dosen] in [0,1]: bukti berbobot, dinormalkan per peminatan."""
    ids = list(D["dosen"].index)
    E = np.zeros((len(D["mhs"]), len(ids)))
    for s, pem in enumerate(D["mhs"].peminatan):
        w = KEDEKATAN[pem]
        raw = np.array([sum(w.get(c, 0) * n for c, n in D["bukti"].get(i, {}).items())
                        for i in ids])
        E[s] = raw / raw.max() if raw.max() > 0 else raw
    return E


def skor_waktu(D):
    """T[mhs, dosen] in [0,1]: irisan slot kosong (calon Penguji 2 ∩ Penguji 1)."""
    ids = list(D["dosen"].index)
    ov = np.zeros((len(D["mhs"]), len(ids)))
    for s, p1 in enumerate(D["mhs"].id_penguji1):
        for j, i in enumerate(ids):
            ov[s, j] = len(D["slots"][i] & D["slots"][int(p1)])
    rng = ov.max() - ov.min()
    T = (ov - ov.min()) / rng if rng > 0 else np.ones_like(ov)
    return T, ov


def kursi_tersisa(D, kuota_penguji_tetap=True):
    """Jumlah kursi Penguji 2 per dosen.

    kuota_penguji_tetap=True  : (default) mahasiswa yang diuji sebagai Penguji 1 ikut
                                mengurangi kuota total 4 (data asli sudah melebihi 4
                                untuk sebagian dosen, jadi sisa dibatasi >= 0).
    kuota_penguji_tetap=False : kuota total (4) hanya untuk Penguji 2.
    """
    cap = {int(i): int(D["kap"].loc[i, "kap_total"]) for i in D["dosen"].index}
    if kuota_penguji_tetap:
        for p1, n in Counter(int(x) for x in D["mhs"].id_penguji1).items():
            cap[p1] = max(cap[p1] - n, 0)
    return cap


def bangun_matriks_biaya(D, alpha=0.7, kuota_penguji_tetap=True):
    """Matriks biaya PERSEGI untuk Hungarian.

    Baris  : mahasiswa (+ baris dummy)
    Kolom  : 'kursi' Penguji 2 (tiap dosen punya sejumlah kursi)
    Biaya  : alpha*(1-keahlian) + (1-alpha)*(1-waktu)
    Terlarang (BIG_M): Penguji 2 = Penguji 1, atau tak ada irisan waktu.
    """
    ids = list(D["dosen"].index)
    E = skor_keahlian(D)
    T, ov = skor_waktu(D)
    base = alpha * (1 - E) + (1 - alpha) * (1 - T)
    base[ov == 0] = BIG_M
    for s, p1 in enumerate(D["mhs"].id_penguji1):
        base[s, ids.index(int(p1))] = BIG_M
    cap = kursi_tersisa(D, kuota_penguji_tetap)
    kolom = [(i, k) for i in ids for k in range(cap[i])]
    n_m, n_k = base.shape[0], len(kolom)
    if n_m > n_k:
        raise ValueError(f"Kursi Penguji 2 ({n_k}) kurang dari jumlah mahasiswa ({n_m}).")
    C = np.zeros((n_k, n_k))                         # baris dummy = 0
    for j, (i, _) in enumerate(kolom):
        C[:n_m, j] = base[:, ids.index(i)]
    return C, kolom, dict(E=E, T=T, overlap=ov, base=base, ids=ids, n_mhs=n_m, cap=cap)
