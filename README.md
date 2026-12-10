# Optimasi Penugasan Penguji Tugas Akhir — Metode Hungarian
Riset Operasi Kelas B (UNS) · Assignment Problem

Setiap mahasiswa sudah punya **Penguji 1** yang tetap (kolom `id_dosen` pada
`data_tugas_akhir_mahasiswa.csv`). Program mencari **Penguji 2** yang berbeda,
sesuai bidang keahlian dan ketersediaan waktu.

## Menjalankan
    pip install -r requirements.txt
    python -m streamlit run app.py   # antarmuka
    python test_hungarian.py         # pengujian (5 tes, SciPy hanya dipakai di tes)
    python export_hasil.py           # hasil -> hasil_penugasan_penguji.xlsx

## Struktur
- hungarian.py  : algoritma Hungarian klasik (reduksi baris/kolom, garis penutup minimum, penyesuaian) + log langkah
- model.py      : pemodelan data -> matriks biaya persegi
- scheduler.py  : tahap 2, penempatan slot waktu (backtracking)
- pipeline.py   : alur utama + pembanding (greedy, acak)
- app.py        : aplikasi Streamlit
- data/         : dataset CSV

## Model
Biaya(mhs i, calon Penguji 2 j) = α·(1 − keahlian) + (1 − α)·(1 − waktu), default α = 0,7
- keahlian : bukti penelitian dosen pada peminatan mahasiswa (bidang serumpun berbobot 0,25–0,5), dinormalkan 0–1
- waktu    : irisan slot kosong calon Penguji 2 ∩ Penguji 1, dinormalkan 0–1
- Terlarang (M = 10^6): Penguji 2 = Penguji 1, atau irisan slot kosong = 0
- Kapasitas: kursi Penguji 2 tiap dosen = 4 dikurangi jumlah mahasiswa yang sudah ia uji sebagai Penguji 1 (minimum 0); kursi menjadi kolom matriks, dan baris dummy berbiaya 0 melengkapinya sampai persegi
- Tahap 2: tiap sidang diberi slot saat Penguji 1 dan Penguji 2 sama-sama kosong; tiap dosen maks 2 sidang/hari (peran Penguji 1 dan 2 dihitung bersama), tak ada dosen di dua sidang pada slot yang sama

## Asumsi (silakan ditinjau kelompok)
1. Dosen pada kolom `id_dosen` diperlakukan sebagai Penguji 1 yang tetap (bukan pembimbing); tiap sidang punya dua penguji berbeda
2. Kuota total 4 dihitung untuk semua sidang yang diuji dosen, baik sebagai Penguji 1 maupun Penguji 2 (default). Data sudah memuat Wiharto (6) dan Heri Prasetyo (5) sebagai Penguji 1, jadi keduanya tidak kebagian Penguji 2. Opsi di sidebar menghitung kuota hanya untuk Penguji 2 (Wiharto lalu menguji 10 mahasiswa)
3. Batas 4 diartikan untuk periode 10 hari data ketersediaan (belum dikonfirmasi)
4. Bobot kedekatan bidang di model.py (KEDEKATAN) adalah keputusan kelompok
5. Ruang sidang dianggap cukup (sidang paralel boleh jika dosennya berbeda)
