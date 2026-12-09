import numpy as np

EPS = 1e-9


def _max_matching(zero):
    n = zero.shape[0]
    match_col = [-1] * n

    def augment(i, seen):
        for j in range(n):
            if zero[i, j] and not seen[j]:
                seen[j] = True
                if match_col[j] == -1 or augment(match_col[j], seen):
                    match_col[j] = i
                    return True
        return False

    for i in range(n):
        augment(i, [False] * n)
    return match_col


def _min_cover(zero):
    n = zero.shape[0]
    match_col = _max_matching(zero)
    match_row = [-1] * n
    for j, i in enumerate(match_col):
        if i != -1:
            match_row[i] = j
    vis_r, vis_c = [False] * n, [False] * n
    stack = [i for i in range(n) if match_row[i] == -1]
    for i in stack:
        vis_r[i] = True
    while stack:
        i = stack.pop()
        for j in range(n):
            if zero[i, j] and not vis_c[j]:
                vis_c[j] = True
                r = match_col[j]
                if r != -1 and not vis_r[r]:
                    vis_r[r] = True
                    stack.append(r)
    rows = [i for i in range(n) if not vis_r[i]]
    cols = [j for j in range(n) if vis_c[j]]
    return rows, cols, match_row


def hungarian(cost, maximize=False, log=False):
    C0 = np.array(cost, dtype=float)
    n, m = C0.shape
    if n != m:
        raise ValueError("Matriks harus persegi; tambahkan dummy baris/kolom.")
    C = (C0.max() - C0) if maximize else C0.copy()
    steps = []

    def snap(nama, M, rows=None, cols=None):
        if log:
            steps.append({"langkah": nama, "matriks": M.copy(),
                          "garis_baris": list(rows or []),
                          "garis_kolom": list(cols or [])})

    snap("Matriks awal", C)
    C = C - C.min(axis=1, keepdims=True)
    snap("Reduksi baris", C)
    C = C - C.min(axis=0, keepdims=True)
    snap("Reduksi kolom", C)

    it = 0
    while True:
        zero = np.abs(C) < EPS
        rows, cols, match_row = _min_cover(zero)
        n_lines = len(rows) + len(cols)
        snap(f"Iterasi {it}: {n_lines} garis penutup", C, rows, cols)
        if n_lines == n:
            break
        covered_r = np.zeros(n, bool); covered_r[rows] = True
        covered_c = np.zeros(n, bool); covered_c[cols] = True
        unc = ~covered_r[:, None] & ~covered_c[None, :]
        d = C[unc].min()
        C[unc] -= d
        C[covered_r[:, None] & covered_c[None, :]] += d
        snap(f"Penyesuaian (d = {d:.4g})", C, rows, cols)
        it += 1

    assignment = [(i, match_row[i]) for i in range(n)]
    total = float(sum(C0[i, j] for i, j in assignment))
    return assignment, total, steps
