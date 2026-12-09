import numpy as np, pandas as pd
from hungarian import hungarian
from model import load_data, bangun_matriks_biaya, BIG_M
from scheduler import jadwalkan


def jalankan(folder, alpha=0.7, wajib_pembimbing=True, log=False):
    D = load_data(folder)
    C, kolom, info = bangun_matriks_biaya(D, alpha, wajib_pembimbing)
    asg, total, steps = hungarian(C, log=log)
    n_m, ids = info["n_mhs"], info["ids"]
    pasangan = []
    for i, j in asg:
        if i < n_m:
            pasangan.append((i, kolom[j][0]))
    jad = jadwalkan(D, pasangan, wajib_pembimbing)
    rows = []
    for s, pg in pasangan:
        j = ids.index(pg)
        sl = jad.get(s) if jad else None
        inf = D["slot_info"].set_index(["tanggal", "slot_id"]).loc[sl] if sl else None
        rows.append({
            "NIM": D["mhs"].nim[s], "Peminatan": D["mhs"].peminatan[s],
            "Pembimbing": D["dosen"].nama_dosen[int(D["mhs"].id_pembimbing[s])],
            "Penguji": D["dosen"].nama_dosen[pg],
            "Skor keahlian": round(info["E"][s, j], 3),
            "Irisan slot": int(info["overlap"][s, j]),
            "Biaya": round(info["base"][s, j], 4),
            "Tanggal": sl[0] if sl else "-", "Hari": inf.hari if sl else "-",
            "Jam": f"{inf.jam_mulai}-{inf.jam_selesai}" if sl else "-"})
    hasil = pd.DataFrame(rows).sort_values(["Tanggal", "Jam"]).reset_index(drop=True)
    return dict(D=D, C=C, kolom=kolom, info=info, asg=asg, total=total,
                steps=steps, hasil=hasil,
                pasangan=pasangan, jadwal_ok=jad is not None)


def baseline(R, n_acak=2000, seed=1):
    D, info, kolom = R["D"], R["info"], R["kolom"]
    ids, base, n_m = info["ids"], info["base"], info["n_mhs"]
    cap0 = {i: int(D["kap"].loc[i, "kap_total"]) for i in ids}
    cap, tot_g = dict(cap0), 0.0
    for s in range(n_m):
        j = min((j for j, i in enumerate(ids) if cap[i] > 0), key=lambda j: base[s, j])
        tot_g += base[s, j]; cap[ids[j]] -= 1
    rng = np.random.default_rng(seed); tots = []
    for _ in range(n_acak):
        cap, t, ok = dict(cap0), 0.0, True
        for s in rng.permutation(n_m):
            cand = [j for j, i in enumerate(ids) if cap[i] > 0 and base[s, j] < BIG_M]
            if not cand: ok = False; break
            j = int(rng.choice(cand)); t += base[s, j]; cap[ids[j]] -= 1
        if ok: tots.append(t)
    return dict(greedy=tot_g, acak_mean=float(np.mean(tots)),
                acak_min=float(np.min(tots)), acak_max=float(np.max(tots)), n=len(tots))
