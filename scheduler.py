"""Tahap 2: menempatkan tiap sidang ke slot waktu (backtracking)."""
from collections import defaultdict


def jadwalkan(D, pasangan):
    """pasangan: list (idx_mhs, id_penguji2). Return dict idx_mhs -> (tanggal, slot).

    Batasan: Penguji 1 dan Penguji 2 sama-sama tersedia di slot itu; tidak ada
    dosen yang berada di dua sidang pada slot yang sama; tiap dosen menguji
    <= kap_hari mahasiswa per hari (dihitung untuk peran Penguji 1 DAN 2).
    """
    mhs = D["mhs"]
    semua = sorted((r.tanggal, r.slot_id) for r in D["slot_info"].itertuples())
    kap_hari = lambda d: int(D["kap"].loc[d, "kap_hari"])
    opsi = {}
    for s, p2 in pasangan:
        p1 = int(mhs.id_penguji1[s])
        ok = D["slots"][p1] & D["slots"][p2]
        opsi[s] = [x for x in semua if x in ok]
    antrian = sorted(pasangan, key=lambda p: len(opsi[p[0]]))   # paling sempit dulu
    sibuk, beban_hari, hasil = defaultdict(set), defaultdict(int), {}

    def rec(k):
        if k == len(antrian):
            return True
        s, p2 = antrian[k]
        pelaku = (int(mhs.id_penguji1[s]), p2)
        for sl in opsi[s]:
            hari = sl[0]
            if any(sl in sibuk[d] for d in pelaku):
                continue
            if any(beban_hari[(d, hari)] >= kap_hari(d) for d in pelaku):
                continue
            for d in pelaku:
                sibuk[d].add(sl)
                beban_hari[(d, hari)] += 1
            hasil[s] = sl
            if rec(k + 1):
                return True
            for d in pelaku:
                sibuk[d].discard(sl)
                beban_hari[(d, hari)] -= 1
            hasil.pop(s, None)
        return False

    return hasil if rec(0) else None
