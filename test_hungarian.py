import numpy as np, sys
sys.path.insert(0, '.')
from scipy.optimize import linear_sum_assignment
from hungarian import hungarian
from pipeline import jalankan

DATA = 'data'

def test_acak_vs_scipy():
    rng = np.random.default_rng(0)
    for n in range(2, 30):
        C = rng.integers(1, 100, (n, n)).astype(float)
        _, tot, _ = hungarian(C)
        r, c = linear_sum_assignment(C)
        assert abs(tot - C[r, c].sum()) < 1e-6

def test_contoh_buku_4x4():
    C = [[9, 2, 7, 8], [6, 4, 3, 7], [5, 8, 1, 8], [7, 6, 9, 4]]
    asg, tot, _ = hungarian(C)
    assert tot == 13 and sorted(j for _, j in asg) == [0, 1, 2, 3]

def test_maksimasi():
    C = [[3, 1], [2, 4]]
    _, tot, _ = hungarian(C, maximize=True)
    assert tot == 7

def test_batasan_dataset():
    R = jalankan(DATA)
    h, D = R['hasil'], R['D']
    r, c = linear_sum_assignment(R['C'])
    assert abs(R['total'] - R['C'][r, c].sum()) < 1e-6
    assert R['jadwal_ok'] and len(h) == len(D['mhs'])
    assert (h.Penguji.value_counts() <= 4).all()                  # kapasitas total
    assert (h.groupby(['Penguji', 'Tanggal']).size() <= 2).all()  # maks 2 / hari
    assert (h.Pembimbing != h.Penguji).all()                      # bukan pembimbing sendiri
    assert (h.groupby(['Penguji', 'Tanggal', 'Jam']).size() == 1).all()  # tak bentrok

if __name__ == '__main__':
    for f in [test_acak_vs_scipy, test_contoh_buku_4x4, test_maksimasi, test_batasan_dataset]:
        f(); print('LULUS', f.__name__)
