# Optimasi Penugasan Penguji Tugas Akhir — Metode Hungarian
Riset Operasi Kelas B (UNS) · Assignment Problem

## Menjalankan
    pip install streamlit scipy pandas numpy openpyxl
    streamlit run app.py          # antarmuka
    python test_hungarian.py      # pengujian (4 tes)
    python export_hasil.py        # hasil -> hasil_penugasan_penguji.xlsx

## Struktur
- hungarian.py  : algoritma Hungarian klasik (reduksi baris/kolom, garis penutup minimum, penyesuaian) + log langkah
- model.py      : pemodelan data -> matriks biaya persegi
- scheduler.py  : tahap 2, penempatan slot waktu (backtracking)
- pipeline.py   : alur utama + pembanding (greedy, acak)
- app.py        : aplikasi Streamlit
- data/         : dataset CSV

## Model
Biaya(mhs i, dosen j) = α·(1 − skor_keahlian) + (1 − α)·(1 − skor_waktu), default α = 0,7
- skor_keahlian : bukti penelitian dosen pada peminatan mahasiswa (bidang serumpun berbobot 0,25–0,5), dinormalkan 0–1
- skor_waktu    : irisan slot kosong penguji ∩ pembimbing, dinormalkan 0–1
- Terlarang (M = 10^6): penguji = pembimbing, atau irisan slot kosong = 0
- Kapasitas: tiap dosen = 4 "kursi" (kolom); matriks 19 mahasiswa dipadatkan jadi 44×44 dengan 25 baris dummy berbiaya 0
- Tahap 2: tiap pasangan (mahasiswa, penguji) diberi slot; maks 2 sidang/hari/penguji, tak ada dosen di dua sidang pada slot yang sama

## Asumsi (silakan ditinjau kelompok)
1. 1 penguji per mahasiswa; pembimbing = kolom id_dosen pada data_tugas_akhir_mahasiswa.csv
2. Pembimbing wajib hadir saat sidang (bisa dimatikan di aplikasi)
3. Bobot kedekatan bidang di model.py (KEDEKATAN) adalah keputusan kelompok
4. Ruang sidang dianggap cukup (sidang paralel boleh jika dosennya berbeda)
