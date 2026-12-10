import numpy as np, sys
import pandas as pd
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

def _periksa(R):
    h, D = R['hasil'], R['D']
    r, c = linear_sum_assignment(R['C'])
    assert abs(R['total'] - R['C'][r, c].sum()) < 1e-6          # sama dengan SciPy
    assert R['jadwal_ok'] and len(h) == len(D['mhs'])
    assert (h['Penguji 1 (tetap)'] != h['Penguji 2']).all()      # dua penguji berbeda
    # peran Penguji 1 dan Penguji 2 digabung untuk batas harian dan bentrok
    p = pd.concat([h[['Penguji 1 (tetap)', 'Tanggal', 'Jam']].set_axis(['Dosen', 'Tanggal', 'Jam'], axis=1),
                   h[['Penguji 2', 'Tanggal', 'Jam']].set_axis(['Dosen', 'Tanggal', 'Jam'], axis=1)])
    assert (p.groupby(['Dosen', 'Tanggal']).size() <= 2).all()   # maks 2 / hari
    assert (p.groupby(['Dosen', 'Tanggal', 'Jam']).size() == 1).all()  # tak bentrok
    return h

def test_kuota_hanya_penguji2():
    h = _periksa(jalankan(DATA, kuota_penguji_tetap=False))
    assert (h['Penguji 2'].value_counts() <= 4).all()            # kuota total Penguji 2

def test_kuota_penguji_tetap():
    R = jalankan(DATA)                                           # default: kuota dihitung total
    h = _periksa(R)
    cap = {R['D']['dosen'].nama_dosen[i]: v for i, v in R['info']['cap'].items()}
    for nama, n in h['Penguji 2'].value_counts().items():
        assert n <= cap[nama]

if __name__ == '__main__':
    for f in [test_acak_vs_scipy, test_contoh_buku_4x4, test_maksimasi,
              test_kuota_hanya_penguji2, test_kuota_penguji_tetap]:
        f(); print('LULUS', f.__name__)
