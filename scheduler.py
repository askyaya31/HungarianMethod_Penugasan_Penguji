"""Tahap 2: menempatkan tiap sidang ke slot waktu (backtracking)."""
from collections import defaultdict


def jadwalkan(D, pasangan, wajib_pembimbing=True):
    """pasangan: list (idx_mhs, id_penguji). Return dict idx_mhs -> (tanggal, slot).

    Batasan: penguji & pembimbing tersedia di slot itu; tidak ada dosen yang
    berada di dua sidang pada slot yang sama; penguji <= kap_hari per hari.
    """
    mhs = D["mhs"]
    urut = sorted(D["slot_info"].itertuples(), key=lambda r: (r.tanggal, r.slot_id))
    semua = [(r.tanggal, r.slot_id) for r in urut]
    opsi = {}
    for s, pg in pasangan:
        pb = int(mhs.id_pembimbing[s])
        ok = D["slots"][pg] & (D["slots"][pb] if wajib_pembimbing else D["slots"][pg])
        opsi[s] = [x for x in semua if x in ok]
    antrian = sorted(pasangan, key=lambda p: len(opsi[p[0]]))   # paling sempit dulu
    sibuk, beban_hari, hasil = defaultdict(set), defaultdict(int), {}

    def rec(k):
        if k == len(antrian):
            return True
        s, pg = antrian[k]
        pb = int(mhs.id_pembimbing[s])
        for sl in opsi[s]:
            hari = sl[0]
            pelaku = {pg, pb}
            if any(sl in sibuk[d] for d in pelaku):
                continue
            if beban_hari[(pg, hari)] >= int(D["kap"].loc[pg, "kap_hari"]):
                continue
            for d in pelaku:
                sibuk[d].add(sl)
            beban_hari[(pg, hari)] += 1
            hasil[s] = sl
            if rec(k + 1):
                return True
            for d in pelaku:
                sibuk[d].discard(sl)
            beban_hari[(pg, hari)] -= 1
            hasil.pop(s, None)
        return False

    return hasil if rec(0) else None
