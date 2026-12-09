import sys; sys.path.insert(0, '.')
from pipeline import jalankan, baseline
import pandas as pd
R = jalankan('data'); bl = baseline(R)
with pd.ExcelWriter('hasil_penugasan_penguji.xlsx') as w:
    R['hasil'].to_excel(w, sheet_name='Hasil', index=False)
    pd.DataFrame({'Metode': ['Hungarian', 'Greedy', 'Acak (rata-rata)', 'Acak (min)', 'Acak (maks)'],
                  'Total biaya': [R['total'], bl['greedy'], bl['acak_mean'], bl['acak_min'], bl['acak_max']]}
                 ).to_excel(w, sheet_name='Pembanding', index=False)
print(R['total'], bl)
