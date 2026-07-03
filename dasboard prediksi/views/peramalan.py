import plotly.express as px  # Gunanya untuk membuat grafik batang prediksi per program studi.
import plotly.graph_objects as go  # Gunanya untuk membuat grafik garis prediksi total atau per prodi.
import streamlit as st  # Gunanya untuk membuat tampilan halaman Peramalan.

from components.ui import atur_label_grafik, kartu_ringkasan, plotly_layout, tambah_padding_y, tampilkan_header, tampilkan_kotak_mulai  # Gunanya mengambil komponen tampilan.
from core.utils import format_label_angka, tombol_download_excel  # Gunanya memformat angka dan membuat tombol unduh.


def tampilkan_peramalan(hasil):  # Fungsi ini menampilkan halaman Peramalan.
    tampilkan_header("Peramalan Pendaftar Tahun Berikutnya", "Pilih semua program studi atau salah satu program studi untuk melihat hasil peramalan.")  # Menampilkan judul halaman.

    data_bersih = hasil["data_bersih"]  # Mengambil data bersih.
    forecast_prodi = hasil["forecast_prodi"]  # Mengambil prediksi per program studi.
    hasil_prediksi = hasil["hasil_prediksi"]  # Mengambil prediksi total pendaftar.
    rekap_prodi = hasil["rekap_prodi"]  # Mengambil rekap program studi.
    tahun_awal = hasil["tahun_awal"]  # Mengambil tahun awal data.
    tahun_akhir = hasil["tahun_akhir"]  # Mengambil tahun terakhir data.
    tahun_prediksi = hasil["tahun_prediksi"]  # Mengambil tahun prediksi otomatis.

    if data_bersih.empty:  # Jika data belum diproses.
        tampilkan_kotak_mulai()  # Menampilkan pesan upload data.
        return  # Menghentikan halaman sampai data tersedia.

    pilihan = ["Semua Program Studi"] + sorted(forecast_prodi["program_studi"].unique().tolist())  # Membuat daftar pilihan peramalan.
    col_filter, col_button = st.columns([2, 1])  # Membagi area filter dan tombol unduh.

    with col_filter:  # Area filter data peramalan.
        pilih_data = st.selectbox("Pilih Data Peramalan", pilihan)  # Selectbox untuk memilih semua prodi atau satu prodi.

    if pilih_data == "Semua Program Studi":  # Jika pengguna memilih semua program studi.
        data_forecast = hasil_prediksi.copy()  # Menggunakan prediksi total pendaftar.
        judul = f"Prediksi Total Pendaftar {tahun_prediksi}"  # Judul grafik total.
    else:  # Jika pengguna memilih satu program studi.
        data_forecast = forecast_prodi[forecast_prodi["program_studi"] == pilih_data].copy()  # Mengambil prediksi prodi terpilih.
        judul = f"Prediksi Pendaftar {pilih_data} {tahun_prediksi}"  # Judul grafik prodi.

    with col_button:  # Area tombol unduh.
        st.write("")  # Spasi agar tombol sejajar.
        st.write("")  # Spasi agar tombol sejajar.
        tombol_download_excel(data_forecast, "hasil_peramalan.xlsx", "Unduh Peramalan", key="download_peramalan_utama")  # Tombol unduh hasil peramalan.

    col_grafik, col_tabel = st.columns([1.2, 1], gap="large")  # Membagi area grafik dan tabel.

    with col_grafik:  # Area grafik peramalan.
        st.markdown(f"### Grafik Peramalan {tahun_prediksi}")  # Judul grafik peramalan.
        fig = go.Figure()  # Membuat objek grafik kosong.
        fig.add_trace(go.Scatter(x=data_forecast["periode"], y=data_forecast["prediksi_jumlah_pendaftar"], text=format_label_angka(data_forecast["prediksi_jumlah_pendaftar"]), mode="lines+markers+text", textposition="top center", name=f"Prediksi {tahun_prediksi}", line=dict(color="#16a34a", width=4, dash="dash"), marker=dict(size=11, color="#16a34a", line=dict(width=2, color="#ffffff"))))  # Menambahkan garis prediksi.
        fig = plotly_layout(fig, title=judul, xaxis_title="Periode", yaxis_title="Prediksi Pendaftar")  # Merapikan layout grafik.
        fig = tambah_padding_y(fig, data_forecast["prediksi_jumlah_pendaftar"])  # Memberi ruang atas grafik.
        fig = atur_label_grafik(fig, "top center")  # Mengatur label angka grafik.
        st.plotly_chart(fig, use_container_width=True)  # Menampilkan grafik.

    with col_tabel:  # Area tabel hasil peramalan.
        st.markdown("### Tabel Hasil Peramalan")  # Judul tabel.
        st.dataframe(data_forecast, use_container_width=True, height=300)  # Menampilkan tabel hasil peramalan.
        total_prediksi = int(data_forecast["prediksi_jumlah_pendaftar"].sum())  # Menghitung total prediksi pada pilihan saat ini.
        kartu_ringkasan(f"Total Prediksi {tahun_prediksi}", f"{total_prediksi:,}".replace(",", "."), "📈")  # Menampilkan kartu total prediksi.

    st.markdown("### Prediksi dan Pola Tren Per Program Studi")  # Judul bagian pola tren prodi.
    tabel_pola_prediksi = rekap_prodi[["program_studi", "pola_tren", "total_histori", "persentase", "prediksi_tahun_depan", "persentase_prediksi"]].copy()  # Mengambil kolom prediksi dan pola tren.

    if pilih_data != "Semua Program Studi":  # Jika pengguna memilih satu prodi.
        tabel_pola_prediksi = tabel_pola_prediksi[tabel_pola_prediksi["program_studi"] == pilih_data]  # Tabel bawah hanya menampilkan prodi yang dipilih.

    tabel_pola_prediksi = tabel_pola_prediksi.rename(columns={"program_studi": "Program Studi", "pola_tren": "Pola Tren", "total_histori": f"Total {tahun_awal}-{tahun_akhir}", "persentase": "Persentase Historis (%)", "prediksi_tahun_depan": f"Prediksi {tahun_prediksi}", "persentase_prediksi": f"Persentase Prediksi {tahun_prediksi} (%)"})  # Mengubah nama kolom agar mudah dibaca pengguna.

    judul_grafik_prodi = f"Prediksi Pendaftar Semua Program Studi Tahun {tahun_prediksi}" if pilih_data == "Semua Program Studi" else f"Prediksi Pendaftar {pilih_data} Tahun {tahun_prediksi}"  # Menentukan judul grafik prodi sesuai pilihan.
    fig_prodi = px.bar(tabel_pola_prediksi, x="Program Studi", y=f"Prediksi {tahun_prediksi}", color="Pola Tren", text=format_label_angka(tabel_pola_prediksi[f"Prediksi {tahun_prediksi}"]), title=judul_grafik_prodi)  # Membuat grafik batang prediksi per prodi.
    fig_prodi.update_traces(textposition="outside", textfont=dict(size=12, color="#0f172a"), marker_line_width=1, marker_line_color="#ffffff")  # Mengatur label dan garis batang.
    fig_prodi = plotly_layout(fig_prodi, title=judul_grafik_prodi, xaxis_title="Program Studi", yaxis_title="Prediksi Pendaftar")  # Merapikan grafik prodi.

    if pilih_data == "Semua Program Studi":  # Jika semua prodi ditampilkan.
        tinggi_grafik = 620  # Grafik dibuat lebih tinggi.
        sudut_label = -35  # Label program studi dimiringkan agar tidak bertumpuk.
        margin_bawah = 160  # Margin bawah diperbesar agar label terbaca.
    else:  # Jika hanya satu prodi ditampilkan.
        tinggi_grafik = 420  # Grafik dibuat lebih pendek.
        sudut_label = 0  # Label tidak perlu dimiringkan.
        margin_bawah = 80  # Margin bawah cukup kecil.

    fig_prodi.update_layout(height=tinggi_grafik, xaxis_tickangle=sudut_label, margin=dict(l=45, r=35, t=90, b=margin_bawah))  # Mengatur tinggi dan label grafik.
    fig_prodi = tambah_padding_y(fig_prodi, tabel_pola_prediksi[f"Prediksi {tahun_prediksi}"], persen=0.30)  # Memberi ruang label di atas batang.
    st.plotly_chart(fig_prodi, use_container_width=True)  # Menampilkan grafik prediksi per program studi.
    st.dataframe(tabel_pola_prediksi, use_container_width=True, height=450)  # Menampilkan tabel prediksi dan pola tren.
    tombol_download_excel(tabel_pola_prediksi, "prediksi_dan_pola_tren_program_studi.xlsx", "Unduh Prediksi dan Pola Tren Program Studi", key="download_pola_prediksi")  # Tombol unduh tabel prediksi dan pola tren.
    st.info(f"Peramalan dihitung menggunakan model SARIMA berdasarkan data historis penerimaan mahasiswa baru periode {tahun_awal} sampai {tahun_akhir} pada bulan aktif penerimaan, yaitu Juni, Juli, dan Agustus. Sistem secara otomatis memprediksi tahun berikutnya, yaitu {tahun_prediksi}.")  # Catatan metode dan periode prediksi.
