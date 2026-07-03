import pandas as pd  # Gunanya untuk membuat tabel tren program studi.
import plotly.express as px  # Gunanya untuk membuat grafik tren historis.
import streamlit as st  # Gunanya untuk membuat tampilan halaman Analisis Tren.

from components.ui import atur_label_grafik, kartu_ringkasan, plotly_layout, tambah_padding_y, tampilkan_header, tampilkan_kotak_mulai  # Gunanya mengambil komponen tampilan.
from core.utils import format_label_angka, tombol_download_excel  # Gunanya memformat angka dan membuat tombol unduh.


def tampilkan_analisis_tren(hasil):  # Fungsi ini menampilkan halaman Analisis Tren.
    tampilkan_header("Analisis Tren Minat Program Studi", "Pilih program studi untuk melihat pola tren historis penerimaan mahasiswa baru.")  # Menampilkan judul halaman.
    rekap_prodi = hasil["rekap_prodi"]  # Mengambil tabel rekap prodi.
    tahun_awal = hasil["tahun_awal"]  # Mengambil tahun awal data.
    tahun_akhir = hasil["tahun_akhir"]  # Mengambil tahun akhir data.
    kolom_tahun = hasil["kolom_tahun"]  # Mengambil daftar kolom tahun.

    if rekap_prodi.empty:  # Jika data belum diproses.
        tampilkan_kotak_mulai()  # Menampilkan pesan upload data.
        return  # Menghentikan halaman sampai data tersedia.

    daftar_prodi = sorted(rekap_prodi["program_studi"].unique())  # Membuat daftar program studi.
    pilih_prodi = st.selectbox("Pilih Program Studi", daftar_prodi)  # Selectbox untuk memilih prodi.
    data_prodi = rekap_prodi[rekap_prodi["program_studi"] == pilih_prodi]  # Mengambil data prodi yang dipilih.

    if not data_prodi.empty:  # Jika data prodi tersedia.
        pola = data_prodi["pola_tren"].iloc[0]  # Mengambil pola tren prodi.
        total = int(data_prodi["total_histori"].iloc[0])  # Mengambil total pendaftar historis prodi.
        persentase = data_prodi["persentase"].iloc[0]  # Mengambil persentase prodi.
        col1, col2, col3 = st.columns(3)  # Membuat tiga kartu ringkasan.
        with col1:  # Kartu pola tren.
            kartu_ringkasan("Pola Tren", pola, "📈")  # Menampilkan pola tren.
        with col2:  # Kartu jumlah historis.
            kartu_ringkasan(f"Jumlah {tahun_awal} hingga {tahun_akhir}", total, "📊")  # Menampilkan total historis.
        with col3:  # Kartu persentase.
            kartu_ringkasan("Persentase", f"{persentase}%", "📌")  # Menampilkan persentase historis.

        data_tren = pd.DataFrame({"tahun": kolom_tahun, "jumlah_pendaftar": [data_prodi[tahun].iloc[0] for tahun in kolom_tahun]})  # Membuat data tren prodi per tahun.
        data_tren["label_pendaftar"] = format_label_angka(data_tren["jumlah_pendaftar"])  # Membuat label angka pada grafik.
        st.markdown("### Grafik Tren Historis")  # Judul grafik tren.
        fig_tren = px.line(data_tren, x="tahun", y="jumlah_pendaftar", text="label_pendaftar", markers=True)  # Membuat grafik garis tren prodi.
        fig_tren.update_traces(line=dict(color="#0b63ce", width=4), marker=dict(size=11, color="#0b63ce", line=dict(width=2, color="#ffffff")))  # Mengatur warna dan titik grafik.
        fig_tren = plotly_layout(fig_tren, title=f"Tren Historis {pilih_prodi}", xaxis_title="Tahun", yaxis_title="Jumlah Pendaftar")  # Merapikan layout grafik.
        fig_tren.update_layout(height=540, margin=dict(l=45, r=35, t=90, b=55))  # Mengatur tinggi grafik.
        fig_tren = tambah_padding_y(fig_tren, data_tren["jumlah_pendaftar"])  # Memberi ruang atas grafik.
        fig_tren = atur_label_grafik(fig_tren, "top center")  # Mengatur label grafik.
        st.plotly_chart(fig_tren, use_container_width=True)  # Menampilkan grafik.

    st.markdown("### Tabel Ringkasan Tren Program Studi")  # Judul tabel ringkasan.
    kolom_tabel_tren = ["program_studi"] + kolom_tahun + ["total_histori", "persentase", "pola_tren"]  # Menentukan kolom tabel tren.
    tabel_ringkasan_tren = rekap_prodi[kolom_tabel_tren].copy()  # Mengambil kolom yang akan ditampilkan.
    st.dataframe(tabel_ringkasan_tren, use_container_width=True, height=420)  # Menampilkan tabel ringkasan tren.
    tombol_download_excel(tabel_ringkasan_tren, "ringkasan_tren_program_studi.xlsx", "Unduh Ringkasan Tren", key="download_tren")  # Tombol unduh tabel tren.
