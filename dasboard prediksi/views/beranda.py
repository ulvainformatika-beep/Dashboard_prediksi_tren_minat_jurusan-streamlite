import pandas as pd  # Gunanya untuk membaca file Excel yang diunggah pengguna.
import plotly.express as px  # Gunanya untuk membuat grafik tren tahunan.
import streamlit as st  # Gunanya untuk membuat komponen halaman Beranda.

from components.ui import atur_label_grafik, kartu_ringkasan, plotly_layout, tambah_padding_y, tampilkan_header, tampilkan_kotak_mulai  # Gunanya mengambil komponen tampilan.
from core.processing import olah_dataset_excel  # Gunanya memproses data Excel menjadi hasil dashboard.
from core.utils import format_label_angka  # Gunanya memformat angka label grafik.


def tampilkan_beranda(hasil):  # Fungsi ini menampilkan halaman Beranda.
    tampilkan_header("Dashboard Prediksi Minat Mahasiswa Baru Menggunakan SARIMA", "Analisis dan peramalan data penerimaan mahasiswa baru Universitas Adzkia.")  # Menampilkan judul halaman.
    st.markdown("### Unggah Data Excel")  # Menampilkan subjudul upload.

    uploaded_file = st.file_uploader("Unggah data penerimaan mahasiswa baru", type=["xlsx", "xls"])  # Gunanya menerima file Excel dari pengguna.
    col_upload1, col_upload2 = st.columns([1, 3])  # Gunanya membagi tombol dan keterangan.

    with col_upload1:  # Area tombol proses.
        proses = st.button("Proses Data")  # Tombol untuk menjalankan cleaning, rekap, dan model.

    with col_upload2:  # Area keterangan.
        st.caption("Unggah file Excel, lalu klik Proses Data untuk menampilkan hasil analisis.")  # Petunjuk penggunaan.

    if proses:  # Jika tombol Proses Data ditekan.
        if uploaded_file is None:  # Jika belum ada file diunggah.
            st.warning("Silakan unggah file Excel terlebih dahulu.")  # Tampilkan peringatan.
        else:  # Jika file sudah diunggah.
            try:  # Gunanya mencegah aplikasi berhenti jika file error.
                df_upload = pd.read_excel(uploaded_file)  # Membaca file Excel menjadi DataFrame.
                st.session_state["hasil_proses"] = olah_dataset_excel(df_upload)  # Memproses data dan menyimpan hasil ke session_state.
                st.success("Data berhasil diproses. Dashboard telah diperbarui.")  # Menampilkan pesan sukses.
                st.rerun()  # Memuat ulang dashboard agar data terbaru tampil.
            except Exception as error:  # Jika proses gagal.
                st.error(f"Proses data gagal: {error}")  # Menampilkan pesan error.

    st.divider()  # Garis pemisah antara upload dan hasil.

    data_bersih = hasil["data_bersih"]  # Mengambil data bersih dari hasil proses.
    monthly_data = hasil["monthly_data"]  # Mengambil data bulanan dari hasil proses.
    rekap_tahun = hasil["rekap_tahun"]  # Mengambil rekap tahunan.
    hasil_prediksi = hasil["hasil_prediksi"]  # Mengambil hasil prediksi total.
    tahun_prediksi = hasil["tahun_prediksi"]  # Mengambil tahun prediksi otomatis.

    if data_bersih.empty:  # Jika data belum tersedia.
        tampilkan_kotak_mulai()  # Menampilkan pesan agar upload file.
        return  # Menghentikan tampilan halaman sampai data tersedia.

    total_data = len(data_bersih)  # Menghitung jumlah data aktif.
    jumlah_prodi = data_bersih["program_studi"].nunique()  # Menghitung jumlah program studi unik.
    periode_awal = str(monthly_data["periode"].iloc[0])  # Mengambil periode awal data.
    periode_akhir = str(monthly_data["periode"].iloc[-1])  # Mengambil periode akhir data.
    total_prediksi = int(hasil_prediksi["prediksi_jumlah_pendaftar"].sum())  # Menghitung total prediksi tahun berikutnya.

    col1, col2, col3,= st.columns(3)  # Membuat 3 kolom kartu ringkasan.
    with col1:  # Kartu pertama.
        kartu_ringkasan("Total Data", f"{total_data:,}".replace(",", "."), "📁", "Jumlah data aktif")  # Menampilkan total data.
    with col2:  # Kartu kedua.
        kartu_ringkasan("Program Studi", jumlah_prodi, "🎓", "Jumlah program studi")  # Menampilkan jumlah prodi.
    with col3:  # Kartu ketiga.
        kartu_ringkasan("Periode Data", f"{periode_awal} sampai {periode_akhir}", "📅", "Periode historis")  # Menampilkan periode data.
   
    st.markdown("### Grafik Tren Pendaftar per Tahun")  # Menampilkan judul grafik tren.
    data_grafik_tahun = rekap_tahun.copy()  # Menyalin data rekap tahun untuk grafik.
    data_grafik_tahun["label_pendaftar"] = format_label_angka(data_grafik_tahun["jumlah_pendaftar"])  # Membuat label angka untuk titik grafik.
    fig_tren = px.line(data_grafik_tahun, x="tahun", y="jumlah_pendaftar", text="label_pendaftar", markers=True)  # Membuat grafik garis jumlah pendaftar tahunan.
    fig_tren.update_traces(line=dict(color="#0b63ce", width=4), marker=dict(size=11, color="#0b63ce", line=dict(width=2, color="#ffffff")))  # Mengatur warna dan titik grafik.
    fig_tren = plotly_layout(fig_tren, title="Tren Pendaftar Mahasiswa Baru", xaxis_title="Tahun", yaxis_title="Jumlah Pendaftar")  # Merapikan layout grafik.
    fig_tren = tambah_padding_y(fig_tren, data_grafik_tahun["jumlah_pendaftar"])  # Memberi ruang atas grafik agar label tidak terpotong.
    fig_tren = atur_label_grafik(fig_tren, "top center")  # Mengatur posisi label grafik.
    st.plotly_chart(fig_tren, use_container_width=True)  # Menampilkan grafik ke halaman Beranda.
