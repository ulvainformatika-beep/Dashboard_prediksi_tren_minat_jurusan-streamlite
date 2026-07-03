import numpy as np  # Gunanya untuk menghitung persentase dan mengisi nilai kondisi.
import pandas as pd  # Gunanya untuk membaca, membersihkan, dan mengolah data PMB.

from config import BULAN_AKTIF, BULAN_MAP, TAHUN_AWAL_DEFAULT  # Gunanya mengambil konfigurasi bulan aktif dan tahun awal.
from core.modeling import buat_forecast_prodi, buat_model_sarima  # Gunanya menjalankan model SARIMA total dan per prodi.
from core.utils import bersihkan_nama_kolom, standarisasi_prodi  # Gunanya membersihkan kolom dan menyamakan nama prodi.


def data_kosong():  # Fungsi ini membuat struktur data awal sebelum file Excel diunggah.
    return {  # Mengembalikan dictionary berisi semua tabel kosong.
        "data_bersih": pd.DataFrame(),  # Menyimpan data bersih setelah cleaning.
        "monthly_data": pd.DataFrame(),  # Menyimpan data agregasi bulanan.
        "rekap_tahun": pd.DataFrame(),  # Menyimpan rekap jumlah pendaftar per tahun.
        "rekap_bulan": pd.DataFrame(),  # Menyimpan rekap jumlah pendaftar per bulan aktif.
        "rekap_prodi": pd.DataFrame(),  # Menyimpan rekap jumlah pendaftar per program studi.
        "evaluasi_model": pd.DataFrame(),  # Menyimpan ringkasan evaluasi model.
        "evaluasi_detail": pd.DataFrame(),  # Menyimpan detail aktual dan prediksi testing.
        "hasil_prediksi": pd.DataFrame(),  # Menyimpan prediksi total tahun berikutnya.
        "forecast_prodi": pd.DataFrame(),  # Menyimpan prediksi per program studi.
        "uji_adf": pd.DataFrame(),  # Menyimpan hasil uji ADF.
        "kandidat_model": pd.DataFrame(),  # Menyimpan hasil kandidat SARIMA.
        "diagnostik_residual": pd.DataFrame(),  # Menyimpan hasil uji residual.
        "tahun_awal": None,  # Menyimpan tahun awal data.
        "tahun_akhir": None,  # Menyimpan tahun terakhir data.
        "tahun_prediksi": None,  # Menyimpan tahun yang diprediksi.
        "kolom_tahun": [],  # Menyimpan daftar tahun untuk tabel tren.
    }


def cari_kolom_tanggal(df):  # Fungsi ini mencari kolom tanggal pada dataset.
    kandidat = [c for c in df.columns if "tanggal" in c]  # Mencari kolom yang mengandung kata tanggal.
    if not kandidat:  # Jika tidak ada kolom tanggal.
        kandidat = [c for c in df.columns if "date" in c]  # Mencari kolom yang mengandung kata date.
    return kandidat[0] if kandidat else None  # Mengembalikan kolom pertama yang cocok.


def siapkan_grid_bulanan(tahun_awal, tahun_akhir):  # Fungsi ini membuat daftar lengkap tahun dan bulan aktif PMB.
    tahun_list = list(range(tahun_awal, tahun_akhir + 1))  # Membuat daftar tahun dari tahun awal sampai tahun akhir.
    grid = pd.MultiIndex.from_product([tahun_list, BULAN_AKTIF], names=["tahun", "bulan"]).to_frame(index=False)  # Membuat kombinasi tahun dan bulan aktif.
    grid["bulan_nama"] = grid["bulan"].map(BULAN_MAP)  # Mengubah nomor bulan menjadi nama bulan.
    grid["periode"] = grid["bulan_nama"] + " " + grid["tahun"].astype(str)  # Membuat label periode seperti Juni 2025.
    grid["periode_ke"] = range(1, len(grid) + 1)  # Membuat nomor urutan time series.
    return grid  # Mengembalikan grid bulanan lengkap.


def klasifikasi_tren(row, tahun_cols):  # Fungsi ini menentukan pola tren program studi.
    nilai = [row[tahun] for tahun in tahun_cols]  # Mengambil jumlah pendaftar dari setiap tahun.
    if nilai[-1] > nilai[0] and nilai[-1] >= nilai[-2]:  # Jika tahun terakhir lebih besar dan tidak turun dari tahun sebelumnya.
        return "Meningkat"  # Kategori tren meningkat.
    if nilai[-1] < nilai[-2]:  # Jika tahun terakhir turun dari tahun sebelumnya.
        return "Fluktuatif menurun"  # Kategori tren fluktuatif menurun.
    if nilai[-1] >= nilai[-2]:  # Jika tahun terakhir sama atau naik dari tahun sebelumnya.
        return "Cenderung meningkat"  # Kategori cenderung meningkat.
    return "Fluktuatif"  # Kategori umum jika tidak masuk kondisi lain.


def olah_dataset_excel(df):  # Fungsi utama untuk cleaning data, agregasi, rekap, evaluasi, dan prediksi.
    df = df.copy()  # Gunanya menyalin data agar data asli tidak berubah.
    df.columns = [bersihkan_nama_kolom(c) for c in df.columns]  # Membersihkan seluruh nama kolom.

    if "jurusan" in df.columns and "program_studi" not in df.columns:  # Jika kolom bernama jurusan ditemukan.
        df = df.rename(columns={"jurusan": "program_studi"})  # Mengubah jurusan menjadi program_studi.

    if "program_studi" not in df.columns:  # Jika kolom program_studi belum ada.
        kandidat_prodi = [c for c in df.columns if "prodi" in c or "program" in c or "jurusan" in c]  # Mencari kolom yang mungkin berisi prodi.
        if kandidat_prodi:  # Jika kandidat kolom prodi ditemukan.
            df = df.rename(columns={kandidat_prodi[0]: "program_studi"})  # Mengubah kolom tersebut menjadi program_studi.

    if "program_studi" not in df.columns:  # Jika tetap tidak ada kolom program_studi.
        raise ValueError("Kolom program_studi atau jurusan tidak ditemukan.")  # Menampilkan error agar file diperbaiki.

    if "tanggal_pendaftar" not in df.columns:  # Jika kolom tanggal_pendaftar belum ada.
        kolom_tanggal = cari_kolom_tanggal(df)  # Mencari kolom yang mengandung tanggal.
        if kolom_tanggal is None:  # Jika kolom tanggal tidak ditemukan.
            raise ValueError("Kolom tanggal pendaftar tidak ditemukan.")  # Menampilkan error file tidak sesuai.
        df = df.rename(columns={kolom_tanggal: "tanggal_pendaftar"})  # Mengubah nama kolom tanggal menjadi tanggal_pendaftar.

    df["tanggal_pendaftar"] = pd.to_datetime(df["tanggal_pendaftar"], errors="coerce")  # Mengubah tanggal menjadi format datetime.
    df = df.dropna(subset=["tanggal_pendaftar"])  # Menghapus baris yang tanggalnya kosong atau tidak valid.
    df = df.drop_duplicates()  # Menghapus data duplikat.
    df["tahun"] = df["tanggal_pendaftar"].dt.year  # Mengambil tahun dari tanggal pendaftar.
    df["bulan"] = df["tanggal_pendaftar"].dt.month  # Mengambil bulan dari tanggal pendaftar.
    df["bulan_nama"] = df["bulan"].map(BULAN_MAP)  # Mengubah nomor bulan menjadi nama bulan.
    df["program_studi"] = df["program_studi"].apply(standarisasi_prodi)  # Menyamakan nama program studi.

    df_bulan_aktif = df[(df["bulan"].isin(BULAN_AKTIF)) & (df["tahun"] >= TAHUN_AWAL_DEFAULT)].copy()  # Mengambil data hanya bulan Juni, Juli, Agustus mulai 2021.
    if df_bulan_aktif.empty:  # Jika tidak ada data bulan aktif.
        raise ValueError("Data bulan aktif Juni, Juli, dan Agustus tidak ditemukan pada file yang diunggah.")  # Memberi pesan error.

    tahun_awal = int(df_bulan_aktif["tahun"].min())  # Menentukan tahun awal otomatis dari data.
    tahun_akhir = int(df_bulan_aktif["tahun"].max())  # Menentukan tahun terakhir otomatis dari data.
    tahun_prediksi = tahun_akhir + 1  # Menentukan tahun prediksi otomatis, yaitu tahun setelah data terakhir.
    df_aktif = df_bulan_aktif[df_bulan_aktif["tahun"].between(tahun_awal, tahun_akhir)].copy()  # Memastikan data berada dalam rentang tahun yang dipakai.

    data_bersih = df_aktif[["tanggal_pendaftar", "tahun", "bulan", "bulan_nama", "program_studi"]].copy()  # Mengambil kolom yang diperlukan sistem.
    data_bersih = data_bersih.sort_values("tanggal_pendaftar")  # Mengurutkan data berdasarkan tanggal.

    grid_bulanan = siapkan_grid_bulanan(tahun_awal, tahun_akhir)  # Membuat grid tahun-bulan aktif.
    hitung_bulanan = df_aktif.groupby(["tahun", "bulan"]).size().reset_index(name="jumlah_pendaftar")  # Menghitung jumlah pendaftar per tahun dan bulan.
    monthly_data = grid_bulanan.merge(hitung_bulanan, on=["tahun", "bulan"], how="left")  # Menggabungkan grid dengan hasil hitung.
    monthly_data["jumlah_pendaftar"] = monthly_data["jumlah_pendaftar"].fillna(0).astype(int)  # Mengisi data kosong dengan nol.
    monthly_data["bulan_nama"] = monthly_data["bulan"].map(BULAN_MAP)  # Menyamakan nama bulan.
    monthly_data["periode"] = monthly_data["bulan_nama"] + " " + monthly_data["tahun"].astype(str)  # Membuat label periode.
    monthly_data["periode_ke"] = range(1, len(monthly_data) + 1)  # Membuat urutan periode.

    rekap_tahun = monthly_data.groupby("tahun")["jumlah_pendaftar"].sum().reset_index().sort_values("tahun")  # Membuat rekap total per tahun.
    rekap_tahun["pertumbuhan_persen"] = (rekap_tahun["jumlah_pendaftar"].pct_change() * 100).round(2)  # Menghitung pertumbuhan tahunan.

    rekap_bulan = monthly_data.pivot_table(index="tahun", columns="bulan_nama", values="jumlah_pendaftar", aggfunc="sum", fill_value=0).reset_index()  # Membuat tabel pivot per bulan.
    for bulan in ["Juni", "Juli", "Agustus"]:  # Memastikan kolom bulan aktif selalu ada.
        if bulan not in rekap_bulan.columns:  # Jika kolom bulan belum ada.
            rekap_bulan[bulan] = 0  # Tambahkan kolom bulan dengan nilai nol.
    rekap_bulan = rekap_bulan[["tahun", "Juni", "Juli", "Agustus"]]  # Mengurutkan kolom bulan.
    rekap_bulan["total"] = rekap_bulan[["Juni", "Juli", "Agustus"]].sum(axis=1)  # Menghitung total per tahun.

    rekap_prodi = df_aktif.groupby(["program_studi", "tahun"]).size().reset_index(name="jumlah_pendaftar")  # Menghitung jumlah pendaftar per prodi dan tahun.
    rekap_prodi_pivot = rekap_prodi.pivot_table(index="program_studi", columns="tahun", values="jumlah_pendaftar", aggfunc="sum", fill_value=0).reset_index()  # Membuat tabel prodi per tahun.
    tahun_cols = list(range(tahun_awal, tahun_akhir + 1))  # Membuat daftar kolom tahun.
    for tahun in tahun_cols:  # Memastikan setiap tahun ada di tabel prodi.
        if tahun not in rekap_prodi_pivot.columns:  # Jika kolom tahun belum ada.
            rekap_prodi_pivot[tahun] = 0  # Tambahkan kolom tahun dengan nol.
    rekap_prodi_pivot["total_histori"] = rekap_prodi_pivot[tahun_cols].sum(axis=1)  # Menghitung total historis setiap prodi.
    total_semua = rekap_prodi_pivot["total_histori"].sum()  # Menghitung total semua prodi.
    rekap_prodi_pivot["persentase"] = np.where(total_semua > 0, (rekap_prodi_pivot["total_histori"] / total_semua * 100).round(2), 0)  # Menghitung persentase historis.
    rekap_prodi_pivot["pola_tren"] = rekap_prodi_pivot.apply(lambda row: klasifikasi_tren(row, tahun_cols), axis=1)  # Menentukan pola tren setiap prodi.

    hasil_model = buat_model_sarima(monthly_data, tahun_prediksi)  # Menjalankan SARIMA untuk total pendaftar.
    forecast_prodi = buat_forecast_prodi(df_aktif, tahun_awal, tahun_akhir, tahun_prediksi)  # Menjalankan prediksi per program studi.

    if not forecast_prodi.empty:  # Jika hasil prediksi per prodi tersedia.
        total_prediksi_prodi = forecast_prodi.groupby("program_studi")["prediksi_jumlah_pendaftar"].sum().reset_index(name="prediksi_tahun_depan")  # Menghitung total prediksi per prodi.
        rekap_prodi_pivot = rekap_prodi_pivot.merge(total_prediksi_prodi, on="program_studi", how="left")  # Menggabungkan prediksi ke tabel rekap prodi.
        rekap_prodi_pivot["prediksi_tahun_depan"] = rekap_prodi_pivot["prediksi_tahun_depan"].fillna(0).astype(int)  # Mengisi prediksi kosong dengan nol.
        total_prediksi = rekap_prodi_pivot["prediksi_tahun_depan"].sum()  # Menghitung total seluruh prediksi prodi.
        rekap_prodi_pivot["persentase_prediksi"] = np.where(total_prediksi > 0, (rekap_prodi_pivot["prediksi_tahun_depan"] / total_prediksi * 100).round(2), 0)  # Menghitung persentase prediksi.
    else:  # Jika prediksi prodi tidak tersedia.
        rekap_prodi_pivot["prediksi_tahun_depan"] = 0  # Prediksi prodi dibuat nol.
        rekap_prodi_pivot["persentase_prediksi"] = 0  # Persentase prediksi dibuat nol.

    rekap_prodi_pivot = rekap_prodi_pivot.sort_values("total_histori", ascending=False)  # Mengurutkan prodi dari total historis terbesar.
    hasil = data_kosong()  # Membuat struktur hasil kosong.
    hasil.update({"data_bersih": data_bersih, "monthly_data": monthly_data, "rekap_tahun": rekap_tahun, "rekap_bulan": rekap_bulan, "rekap_prodi": rekap_prodi_pivot, "forecast_prodi": forecast_prodi, "tahun_awal": tahun_awal, "tahun_akhir": tahun_akhir, "tahun_prediksi": tahun_prediksi, "kolom_tahun": tahun_cols})  # Menyimpan hasil pengolahan data.
    hasil.update(hasil_model)  # Menambahkan hasil model SARIMA ke dictionary hasil.
    return hasil  # Mengembalikan semua hasil ke dashboard.
