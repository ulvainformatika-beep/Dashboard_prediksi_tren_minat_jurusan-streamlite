import plotly.express as px  # Gunanya untuk membuat grafik historis bulanan.
import streamlit as st  # Gunanya untuk membuat tampilan halaman Data Historis.

from components.ui import atur_label_grafik, plotly_layout, tambah_padding_y, tampilkan_header, tampilkan_kotak_mulai  # Gunanya mengambil komponen tampilan.
from core.utils import format_label_angka, tombol_download_excel  # Gunanya memformat angka dan membuat tombol unduh.


def tampilkan_data_historis(hasil):  # Fungsi ini menampilkan halaman Data Historis.
    tampilkan_header("Data Historis Penerimaan Mahasiswa Baru", "Menampilkan data historis berdasarkan filter program studi dan tahun.")  # Menampilkan judul halaman.
    data_bersih = hasil["data_bersih"]  # Mengambil data bersih dari hasil proses.

    if data_bersih.empty:  # Jika data belum diproses.
        tampilkan_kotak_mulai()  # Menampilkan pesan untuk upload data.
        return  # Menghentikan halaman sampai data tersedia.

    daftar_prodi = ["Semua Program Studi"] + sorted(data_bersih["program_studi"].unique())  # Membuat daftar filter prodi.
    daftar_tahun = ["Semua Tahun"] + sorted(data_bersih["tahun"].unique().tolist())  # Membuat daftar filter tahun.
    col1, col2, col3 = st.columns([2, 2, 1], gap="large")  # Membagi area filter dan tombol unduh.

    with col1:  # Kolom filter program studi.
        pilih_prodi = st.selectbox("Pilih Program Studi", daftar_prodi)  # Selectbox untuk memilih prodi.
    with col2:  # Kolom filter tahun.
        pilih_tahun = st.selectbox("Pilih Tahun", daftar_tahun)  # Selectbox untuk memilih tahun.

    data_filter = data_bersih.copy()  # Menyalin data agar filter tidak mengubah data utama.
    if pilih_prodi != "Semua Program Studi":  # Jika pengguna memilih prodi tertentu.
        data_filter = data_filter[data_filter["program_studi"] == pilih_prodi]  # Menyaring data sesuai prodi.
    if pilih_tahun != "Semua Tahun":  # Jika pengguna memilih tahun tertentu.
        data_filter = data_filter[data_filter["tahun"] == pilih_tahun]  # Menyaring data sesuai tahun.

    tabel_historis = data_filter.groupby(["tahun", "bulan", "bulan_nama"]).size().reset_index(name="jumlah_pendaftar").sort_values(["tahun", "bulan"])  # Menghitung data historis sesuai filter.

    with col3:  # Area tombol unduh.
        st.write("")  # Spasi agar tombol sejajar.
        st.write("")  # Spasi agar tombol sejajar.
        if not tabel_historis.empty:  # Jika tabel tidak kosong.
            tombol_download_excel(tabel_historis, "data_historis_filter.xlsx", "Unduh Data", key="download_data_historis")  # Tombol unduh data historis.

    st.markdown("<br>", unsafe_allow_html=True)  # Memberi jarak antara filter dan isi.
    col_tabel, col_grafik = st.columns([1.08, 1], gap="large")  # Membagi area tabel dan grafik.

    with col_tabel:  # Area tabel historis.
        st.markdown('<div style="height:70px; display:flex; align-items:flex-end;"><h3 style="margin:0; color:#082f63; font-weight:900;">Tabel Data Historis</h3></div>', unsafe_allow_html=True)  # Judul tabel.
        st.dataframe(tabel_historis, use_container_width=True, height=520)  # Menampilkan tabel historis.

    with col_grafik:  # Area grafik historis.
        st.markdown('<div style="height:70px; display:flex; align-items:flex-end;"><h3 style="margin:0; color:#082f63; font-weight:900; line-height:1.15;">Bagan Pola Penerimaan Bulanan</h3></div>', unsafe_allow_html=True)  # Judul grafik.
        if not tabel_historis.empty:  # Jika tabel ada isinya.
            data_grafik_historis = tabel_historis.copy()  # Menyalin tabel untuk grafik.
            data_grafik_historis["tahun_label"] = data_grafik_historis["tahun"].astype(str)  # Membuat label tahun untuk warna garis.
            data_grafik_historis["label_pendaftar"] = format_label_angka(data_grafik_historis["jumlah_pendaftar"])  # Membuat label angka pada titik grafik.
            fig = px.line(data_grafik_historis, x="bulan_nama", y="jumlah_pendaftar", color="tahun_label", text="label_pendaftar", markers=True, category_orders={"bulan_nama": ["Juni", "Juli", "Agustus"]})  # Membuat grafik garis bulan aktif.
            fig.update_traces(marker=dict(size=10, line=dict(width=2, color="#ffffff")), line=dict(width=3))  # Mengatur titik dan garis grafik.
            fig = plotly_layout(fig, title="Pola Penerimaan Bulanan", xaxis_title="Bulan", yaxis_title="Jumlah Pendaftar")  # Merapikan layout grafik.
            fig.update_layout(height=520, legend_title_text="Tahun", margin=dict(l=45, r=35, t=80, b=50))  # Mengatur tinggi grafik.
            fig = tambah_padding_y(fig, data_grafik_historis["jumlah_pendaftar"])  # Memberi ruang atas grafik.
            fig = atur_label_grafik(fig, "top center")  # Mengatur label angka grafik.
            st.plotly_chart(fig, use_container_width=True)  # Menampilkan grafik historis.
        else:  # Jika data kosong setelah filter.
            st.warning("Data tidak tersedia untuk filter yang dipilih.")  # Menampilkan peringatan.
