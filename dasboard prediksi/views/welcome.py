import streamlit as st  # Gunanya untuk membuat halaman awal dan tombol masuk dashboard.

from config import BG_PATH  # Gunanya mengambil lokasi gambar background kampus.
from core.utils import image_to_base64  # Gunanya mengubah gambar background menjadi base64.


def halaman_selamat_datang():  # Fungsi ini menampilkan halaman selamat datang sebelum masuk dashboard.
    bg_base64 = image_to_base64(BG_PATH)  # Gunanya membaca gambar kampus dan mengubahnya menjadi base64.

    if bg_base64:  # Jika gambar background berhasil ditemukan.
        background_css = f"""
        background:
            linear-gradient(rgba(0, 43, 92, 0.78), rgba(0, 29, 61, 0.88)),
            url("data:image/png;base64,{bg_base64}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
        """  # Gunanya membuat background dengan gambar kampus dan lapisan gelap agar teks jelas.
    else:  # Jika gambar background tidak ditemukan.
        background_css = "background: linear-gradient(180deg, #002b5c 0%, #001d3d 100%);"  # Gunanya memakai warna biru sebagai pengganti background.

    st.markdown(  # Gunanya memasukkan CSS khusus halaman awal.
        f"""
        <style>
        .stApp {{ {background_css} }} /* Gunanya memasang background halaman awal. */
        header[data-testid="stHeader"] {{ background: rgba(255,255,255,0.05) !important; border-bottom: none !important; }} /* Gunanya membuat header transparan. */
        section[data-testid="stSidebar"] {{ display: none !important; }} /* Gunanya menyembunyikan sidebar sebelum masuk dashboard. */
        .block-container {{ padding-top: 2rem !important; padding-bottom: 1rem !important; max-width: 1000px !important; }} /* Gunanya membuat konten muat satu layar. */
        .judul-awal {{ text-align: center; color: white; font-size: 34px; font-weight: 900; line-height: 1.2; margin-top: 20px; margin-bottom: 14px; }} /* Gunanya mengatur judul utama. */
        .deskripsi-awal {{ text-align: center; color: #e2e8f0; font-size: 15px; line-height: 1.5; max-width: 850px; margin: 0 auto 25px auto; }} /* Gunanya mengatur deskripsi sistem. */
        .kotak-awal {{ background: rgba(255,255,255,0.15); border: 1px solid rgba(255,255,255,0.25); border-radius: 18px; padding: 24px; max-width: 650px; margin: 0 auto 22px auto; text-align: center; }} /* Gunanya mengatur kotak informasi tengah. */
        .kotak-awal h3 {{ color: white !important; font-size: 24px; font-weight: 900; margin-bottom: 10px; }} /* Gunanya mengatur judul kotak. */
        .kotak-awal p {{ color: #e2e8f0 !important; font-size: 14px; line-height: 1.5; margin-bottom: 0; }} /* Gunanya mengatur teks kotak. */
        .info-awal {{ display: flex; justify-content: center; gap: 12px; margin-bottom: 18px; flex-wrap: wrap; }} /* Gunanya mengatur kartu kecil bawah. */
        .info-card {{ background: rgba(255,255,255,0.14); border: 1px solid rgba(255,255,255,0.22); border-radius: 12px; padding: 10px 16px; color: white; text-align: center; min-width: 130px; }} /* Gunanya membuat kartu kecil. */
        .info-card b {{ display: block; font-size: 15px; }} /* Gunanya mengatur teks utama kartu kecil. */
        .info-card span {{ font-size: 11px; color: #dbeafe; }} /* Gunanya mengatur keterangan kartu kecil. */
        </style>
        """,
        unsafe_allow_html=True,  # Gunanya mengizinkan CSS berjalan.
    )

    st.markdown(  # Gunanya menampilkan isi halaman awal.
        """
        <div class="judul-awal">Selamat Datang di Dashboard Prediksi Minat Mahasiswa Baru</div>
        <div class="deskripsi-awal">
            Sistem ini digunakan untuk mengolah data penerimaan mahasiswa baru Universitas Adzkia,
            menganalisis tren minat program studi, serta memprediksi jumlah pendaftar
            pada tahun berikutnya menggunakan metode SARIMA.
        </div>
        <div class="kotak-awal">
            <h3>Dashboard SARIMA PMB Universitas Adzkia</h3>
            <p>Tekan tombol di bawah ini untuk masuk ke dashboard dan melihat data historis, analisis tren, hasil peramalan, serta tabel hasil pengolahan data.</p>
        </div>
        <div class="info-awal">
            <div class="info-card"><b>Data PMB</b><span>Data historis</span></div>
            <div class="info-card"><b>SARIMA</b><span>Metode prediksi</span></div>
            <div class="info-card"><b>Forecast</b><span>Tahun berikutnya</span></div>
        </div>
        """,
        unsafe_allow_html=True,  # Gunanya mengizinkan HTML tampil.
    )

    col1, col2, col3 = st.columns([1.5, 1, 1.5])  # Gunanya menempatkan tombol di tengah halaman.
    with col2:  # Area kolom tengah untuk tombol.
        if st.button("Masuk Dashboard", use_container_width=True):  # Tombol untuk masuk ke dashboard utama.
            st.session_state["masuk_dashboard"] = True  # Gunanya menyimpan status bahwa pengguna sudah masuk dashboard.
            st.rerun()  # Gunanya memuat ulang aplikasi agar masuk ke halaman dashboard.
