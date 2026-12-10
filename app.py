"""Aplikasi Streamlit: Optimasi Penugasan Penguji 2 TA (Metode Hungarian).
Jalankan:  python -m streamlit run app.py
"""
import os, sys, io
import numpy as np, pandas as pd, streamlit as st
sys.path.insert(0, os.path.dirname(__file__))
from pipeline import jalankan, baseline

st.set_page_config(page_title="Penugasan Penguji TA", layout="wide")
st.title("Optimasi Penugasan Penguji Tugas Akhir")
st.caption("Riset Operasi Kelas B · Assignment Problem · Metode Hungarian · "
           "Penguji 1 sudah tetap dari data, model mencari Penguji 2")

FOLDER = os.path.join(os.path.dirname(__file__), "data")

with st.sidebar:
    st.header("Parameter")
    alpha = st.slider("Bobot keahlian (α)", 0.0, 1.0, 0.7, 0.05,
                      help="Biaya = α·(1−keahlian) + (1−α)·(1−ketersediaan waktu)")
    kuota_tetap = st.checkbox("Kuota 4 juga dihitung untuk Penguji 1", True,
                              help="Bila aktif, mahasiswa yang sudah diuji seorang dosen sebagai "
                                   "Penguji 1 mengurangi kursi dosen itu sebagai Penguji 2.")
    langkah = st.checkbox("Tampilkan langkah iterasi Hungarian", False)

try:
    R = jalankan(FOLDER, alpha, kuota_tetap, log=langkah)
except Exception as e:
    st.error(f"Gagal memuat data: {e}"); st.stop()

c1, c2, c3 = st.columns(3)
c1.metric("Mahasiswa", len(R["D"]["mhs"]))
c2.metric("Dosen", len(R["D"]["dosen"]))
c3.metric("Total biaya Penguji 2 (Hungarian)", f"{R['total']:.4f}")

tab1, tab2, tab3, tab4 = st.tabs(["Hasil & Jadwal", "Matriks Biaya", "Pembanding", "Langkah Hungarian"])
with tab1:
    if not R["jadwal_ok"]:
        st.warning("Penjadwalan slot tidak menemukan solusi layak.")
    st.dataframe(R["hasil"], width="stretch", hide_index=True)
    st.write("Jumlah mahasiswa yang diuji sebagai Penguji 2 per dosen:")
    st.bar_chart(R["hasil"]["Penguji 2"].value_counts())
    buf = io.BytesIO()
    R["hasil"].to_excel(buf, index=False)
    st.download_button("Unduh hasil (.xlsx)", buf.getvalue(), "hasil_penugasan_penguji.xlsx")
with tab2:
    info, D = R["info"], R["D"]
    cols = [D["dosen"].nama_dosen[i].split(",")[0] for i in info["ids"]]
    b = pd.DataFrame(np.where(info["base"] >= 1e5, np.nan, info["base"]),
                     index=D["mhs"].nim, columns=cols).round(3)
    st.write("Biaya mahasiswa × calon Penguji 2 (kosong = terlarang: sama dengan Penguji 1 / tak ada irisan waktu).")
    st.dataframe(b, width="stretch")
    st.caption(f"Matriks persegi untuk Hungarian: {R['C'].shape[0]}×{R['C'].shape[1]} "
               "(kolom = kursi Penguji 2 per dosen, baris dummy berbiaya 0).")
with tab3:
    bl = baseline(R)
    st.table(pd.DataFrame({"Metode": ["Hungarian (optimal)", "Greedy berurutan",
                                       f"Acak rata-rata ({bl['n']}x)"],
                           "Total biaya": [R["total"], bl["greedy"], bl["acak_mean"]]}))
with tab4:
    if not langkah:
        st.info("Aktifkan 'Tampilkan langkah iterasi' di sidebar.")
    else:
        n_m = R["info"]["n_mhs"]
        for s in R["steps"]:
            with st.expander(f"{s['langkah']}"):
                st.write(f"Garis baris: {s['garis_baris']} · garis kolom: {s['garis_kolom']}")
                st.dataframe(pd.DataFrame(np.round(s["matriks"][:n_m, :], 3)), width="stretch")
