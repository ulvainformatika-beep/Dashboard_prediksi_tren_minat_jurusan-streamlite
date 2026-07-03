import base64  # Gunanya untuk mengubah gambar menjadi teks base64 agar bisa dipakai sebagai background CSS.
import io  # Gunanya untuk membuat file Excel di memori tanpa harus menyimpan file sementara.
import re  # Gunanya untuk membersihkan teks, spasi, dan nama kolom dengan pola tertentu.

import numpy as np  # Gunanya untuk perhitungan numerik, array, dan nilai error.
import pandas as pd  # Gunanya untuk membaca, membersihkan, dan mengolah data tabel.
import streamlit as st  # Gunanya untuk membuat tombol unduh dan tampilan dashboard.


def image_to_base64(image_path):  # Fungsi ini mengubah gambar lokal menjadi format base64.
    if not image_path.exists():  # Gunanya mengecek apakah file gambar benar-benar ada.
        return None  # Jika file tidak ada, fungsi mengembalikan nilai kosong.

    with open(image_path, "rb") as img_file:  # Gunanya membuka file gambar dalam bentuk binary.
        return base64.b64encode(img_file.read()).decode()  # Gunanya mengubah gambar menjadi teks base64.


def bersihkan_nama_kolom(nama):  # Fungsi ini membersihkan nama kolom Excel agar mudah diproses.
    nama = str(nama).strip().lower()  # Gunanya mengubah nama kolom menjadi huruf kecil dan menghapus spasi pinggir.
    nama = re.sub(r"\s+", "_", nama)  # Gunanya mengganti spasi di tengah nama kolom menjadi underscore.
    nama = nama.replace("-", "_")  # Gunanya mengganti tanda minus menjadi underscore agar nama kolom seragam.
    return nama  # Mengembalikan nama kolom yang sudah rapi.


def standarisasi_prodi(x):  # Fungsi ini menyamakan variasi penulisan program studi.
    teks = str(x).strip()  # Gunanya mengubah nilai program studi menjadi teks dan menghapus spasi pinggir.
    teks_lower = re.sub(r"\s+", " ", teks.lower())  # Gunanya membuat teks kecil semua dan merapikan spasi berlebih.

    mapping = {  # Gunanya sebagai kamus pengganti nama prodi yang penulisannya berbeda-beda.
        "pg-paud": "PG-PAUD",  # Variasi PG-PAUD disamakan.
        "pg paud": "PG-PAUD",  # Variasi PG PAUD disamakan.
        "pgpaud": "PG-PAUD",  # Variasi PGPAUD disamakan.
        "pgsd": "PGSD",  # Variasi PGSD disamakan.
        "pg-sd": "PGSD",  # Variasi PG-SD disamakan.
        "pg sd": "PGSD",  # Variasi PG SD disamakan.
        "pbi": "PBI",  # Singkatan PBI dipertahankan.
        "pendidikan bahasa inggris": "PBI",  # Nama panjang Pendidikan Bahasa Inggris disamakan menjadi PBI.
        "t. informatika": "Informatika",  # Singkatan Teknik Informatika disamakan.
        "teknik informatika": "Informatika",  # Teknik Informatika disamakan menjadi Informatika.
        "informatika": "Informatika",  # Informatika dibuat konsisten.
        "sistem informasi": "Sistem Informasi",  # Sistem Informasi dibuat konsisten.
        "teknik industri": "Teknik Industri",  # Teknik Industri dibuat konsisten.
        "gizi": "Gizi",  # Gizi dibuat konsisten.
        "agribisnis": "Agribisnis",  # Agribisnis dibuat konsisten.
        "manajemen ritel": "Manajemen Ritel",  # Manajemen Ritel dibuat konsisten.
        "matematika": "Pendidikan Matematika",  # Matematika disamakan menjadi Pendidikan Matematika.
        "pendidikan matematika": "Pendidikan Matematika",  # Pendidikan Matematika dibuat konsisten.
        "pend. matematika": "Pendidikan Matematika",  # Singkatan Pend. Matematika disamakan.
        "pend matematika": "Pendidikan Matematika",  # Singkatan Pend Matematika disamakan.
        "pendidikan fisika": "Pendidikan Fisika",  # Pendidikan Fisika dibuat konsisten.
        "kewirausahaan": "Kewirausahaan",  # Kewirausahaan dibuat konsisten.
        "teknik sipil": "Teknik Sipil",  # Teknik Sipil dibuat konsisten.
        "pendidikan khusus": "Pendidikan Khusus",  # Pendidikan Khusus dibuat konsisten.
        "hukum bisnis": "Hukum Bisnis",  # Hukum Bisnis dibuat konsisten.
        "dkv": "DKV",  # DKV dibuat konsisten.
        "desain komunikasi visual": "DKV",  # Nama panjang DKV disamakan.
    }

    return mapping.get(teks_lower, teks.title())  # Jika nama ada di mapping maka diganti, jika tidak maka dibuat Title Case.


def hitung_mape(y_true, y_pred):  # Fungsi ini menghitung MAPE atau rata-rata persentase kesalahan prediksi.
    y_true = np.asarray(y_true, dtype=float)  # Gunanya mengubah data aktual menjadi array angka.
    y_pred = np.asarray(y_pred, dtype=float)  # Gunanya mengubah data prediksi menjadi array angka.

    mask = y_true != 0  # Gunanya menghindari pembagian dengan nol saat menghitung MAPE.

    if mask.sum() == 0:  # Gunanya mengecek apakah semua data aktual bernilai nol.
        return np.nan  # Jika semua nol, MAPE tidak dapat dihitung.

    return np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100  # Rumus MAPE dalam persen.


def to_excel_bytes(df):  # Fungsi ini mengubah DataFrame menjadi file Excel dalam bentuk bytes.
    output = io.BytesIO()  # Gunanya membuat tempat penyimpanan sementara di memori.
    with pd.ExcelWriter(output, engine="openpyxl") as writer:  # Gunanya menulis DataFrame ke format Excel.
        df.to_excel(writer, index=False, sheet_name="Data")  # Gunanya menyimpan data ke sheet bernama Data tanpa index.
    return output.getvalue()  # Mengembalikan file Excel dalam bentuk bytes.


def tombol_download_excel(df, nama_file, label, key=None):  # Fungsi ini membuat tombol unduh file Excel di Streamlit.
    st.download_button(  # Komponen tombol unduh bawaan Streamlit.
        label=label,  # Teks yang tampil pada tombol.
        data=to_excel_bytes(df),  # Data yang diunduh dalam format Excel.
        file_name=nama_file,  # Nama file saat diunduh pengguna.
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",  # Tipe file Excel.
        key=key,  # Key digunakan agar tombol tidak bentrok dengan tombol lain.
    )


def format_label_angka(data, desimal=0):  # Fungsi ini membuat angka pada grafik menjadi lebih rapi.
    hasil = []  # Gunanya menampung label angka yang sudah diformat.

    for nilai in data:  # Mengulang setiap nilai angka pada data.
        if pd.isna(nilai):  # Gunanya mengecek apakah nilai kosong.
            hasil.append("")  # Jika kosong, label dibuat kosong.
        else:
            if desimal == 0:  # Jika tidak membutuhkan angka desimal.
                teks = f"{int(round(float(nilai))):,}".replace(",", ".")  # Angka diformat ribuan Indonesia.
            else:  # Jika membutuhkan angka desimal.
                teks = f"{float(nilai):,.{desimal}f}"  # Angka diformat dengan jumlah desimal tertentu.
                teks = teks.replace(",", "X").replace(".", ",").replace("X", ".")  # Menyesuaikan format Indonesia.
            hasil.append(teks)  # Menambahkan teks angka ke daftar hasil.

    return hasil  # Mengembalikan seluruh label angka.
