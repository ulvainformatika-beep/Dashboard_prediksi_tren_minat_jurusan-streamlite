DASHBOARD SARIMA PMB UNIVERSITAS ADZKIA - VERSI MODULAR DENGAN KOMENTAR

Cara menjalankan:
1. Buka folder ini di Visual Studio Code.
2. Pastikan file berikut ada di folder utama:
   - app.py
   - config.py
   - requirements.txt
   - logo_adzkia.png
   - bg_kampus.png
   - folder components
   - folder core
   - folder views
3. Buka terminal di folder ini.
4. Jalankan perintah:
   pip install -r requirements.txt
5. Jalankan aplikasi:
   streamlit run app.py

Penjelasan struktur folder:
- app.py: file utama untuk menjalankan aplikasi, session_state, sidebar, dan navigasi.
- config.py: berisi pengaturan bulan aktif, tahun awal, path logo, path background, dan parameter SARIMA.
- components/ui.py: berisi kode tampilan seperti CSS, header, kartu ringkasan, logo sidebar, dan layout grafik.
- core/utils.py: berisi fungsi bantu seperti membersihkan nama kolom, standarisasi prodi, format angka, dan tombol download.
- core/modeling.py: berisi proses SARIMA, evaluasi model, uji ADF, prediksi total, dan prediksi per program studi.
- core/processing.py: berisi proses membaca data, cleaning, agregasi, rekap tahun, rekap bulan, rekap prodi, dan pemanggilan model.
- views/welcome.py: halaman Selamat Datang.
- views/beranda.py: halaman Beranda dan upload data.
- views/data_historis.py: halaman Data Historis.
- views/analisis_tren.py: halaman Analisis Tren.
- views/peramalan.py: halaman Peramalan.

Catatan:
- Background halaman awal memakai file bg_kampus.png.
- Logo sidebar memakai file logo_adzkia.png.
- Sistem otomatis memprediksi tahun setelah tahun terakhir pada data yang diunggah.
