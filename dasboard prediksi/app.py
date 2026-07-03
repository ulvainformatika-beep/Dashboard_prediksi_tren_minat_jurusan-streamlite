import warnings  # Gunanya untuk menyembunyikan warning agar tampilan terminal lebih bersih.

import streamlit as st  # Gunanya untuk menjalankan aplikasi dashboard Streamlit.

from components.ui import load_dashboard_css, tampilkan_logo_sidebar  # Gunanya mengambil CSS utama dan logo sidebar.
from core.processing import data_kosong  # Gunanya membuat data awal kosong sebelum upload Excel.
from views.analisis_tren import tampilkan_analisis_tren  # Gunanya memanggil halaman Analisis Tren.
from views.beranda import tampilkan_beranda  # Gunanya memanggil halaman Beranda.
from views.data_historis import tampilkan_data_historis  # Gunanya memanggil halaman Data Historis.
from views.peramalan import tampilkan_peramalan  # Gunanya memanggil halaman Peramalan.
from views.welcome import halaman_selamat_datang  # Gunanya memanggil halaman Selamat Datang.

warnings.filterwarnings("ignore")  # Gunanya menyembunyikan peringatan library agar aplikasi lebih rapi.

st.set_page_config(  # Gunanya mengatur identitas dan layout halaman Streamlit.
    page_title="Dashboard SARIMA PMB Universitas Adzkia",  # Judul tab browser.
    page_icon="📊",  # Ikon tab browser.
    layout="wide",  # Layout dibuat lebar agar grafik dan tabel lebih nyaman dilihat.
)

load_dashboard_css()  # Gunanya memuat CSS utama dashboard.


# ============================================================
# SESSION STATE
# ============================================================

if "masuk_dashboard" not in st.session_state:  # Gunanya mengecek apakah status masuk dashboard sudah ada.
    st.session_state["masuk_dashboard"] = False  # Jika belum ada, status awal dibuat belum masuk dashboard.

if "hasil_proses" not in st.session_state:  # Gunanya mengecek apakah hasil proses data sudah ada.
    st.session_state["hasil_proses"] = data_kosong()  # Jika belum ada, hasil proses dibuat kosong.

if not st.session_state["masuk_dashboard"]:  # Jika pengguna belum menekan tombol Masuk Dashboard.
    halaman_selamat_datang()  # Tampilkan halaman selamat datang.
    st.stop()  # Hentikan proses agar halaman utama tidak tampil sebelum masuk.

hasil = st.session_state["hasil_proses"]  # Mengambil hasil proses data dari session_state.


# ============================================================
# SIDEBAR NAVIGASI
# ============================================================

MENU_MAP = {  # Gunanya menghubungkan teks menu dengan nama internal halaman.
    "🏠 Beranda": "Home",  # Menu Beranda.
    "📊 Data Historis": "Historical Data",  # Menu Data Historis.
    "📈 Analisis Tren": "Trend Analysis",  # Menu Analisis Tren.
    "🔮 Forecasting": "Forecasting",  # Menu Peramalan.
}

with st.sidebar:  # Gunanya membuat seluruh isi sidebar.
    tampilkan_logo_sidebar()  # Menampilkan logo dan identitas kampus.

    if st.button("Halaman Awal"):  # Tombol untuk kembali ke halaman selamat datang.
        st.session_state["masuk_dashboard"] = False  # Mengubah status agar kembali ke halaman awal.
        st.rerun()  # Memuat ulang aplikasi.

    st.markdown("### Navigasi")  # Judul bagian navigasi.
    menu_label = st.radio("Navigasi", list(MENU_MAP.keys()), label_visibility="collapsed")  # Membuat pilihan menu di sidebar.
    menu = MENU_MAP[menu_label]  # Mengubah label menu menjadi nama internal halaman.

    st.divider()  # Garis pemisah sidebar.
    st.markdown("### Informasi")  # Judul bagian informasi.

    if not hasil["data_bersih"].empty:  # Jika data sudah diproses.
        st.success("Status data: tersedia")  # Menampilkan status data tersedia.
        st.write(f"Data aktif: {len(hasil['data_bersih'])} baris")  # Menampilkan jumlah data aktif.
        st.write(f"Periode data: {hasil['tahun_awal']} - {hasil['tahun_akhir']}")  # Menampilkan periode data.
        st.write(f"Tahun prediksi: {hasil['tahun_prediksi']}")  # Menampilkan tahun prediksi.
    else:  # Jika data belum diproses.
        st.warning("Status data: belum tersedia")  # Menampilkan status belum tersedia.
        st.write("Unggah file Excel pada halaman Beranda untuk memulai analisis.")  # Menampilkan petunjuk upload.


# ============================================================
# ROUTING HALAMAN
# ============================================================

if menu == "Home":  # Jika menu Beranda dipilih.
    tampilkan_beranda(hasil)  # Menampilkan halaman Beranda.
elif menu == "Historical Data":  # Jika menu Data Historis dipilih.
    tampilkan_data_historis(hasil)  # Menampilkan halaman Data Historis.
elif menu == "Trend Analysis":  # Jika menu Analisis Tren dipilih.
    tampilkan_analisis_tren(hasil)  # Menampilkan halaman Analisis Tren.
elif menu == "Forecasting":  # Jika menu Peramalan dipilih.
    tampilkan_peramalan(hasil)  # Menampilkan halaman Peramalan.
