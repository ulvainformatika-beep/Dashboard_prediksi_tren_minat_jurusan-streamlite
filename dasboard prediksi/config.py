from pathlib import Path  # Gunanya untuk membaca lokasi folder project secara otomatis.

BASE_DIR = Path(__file__).parent  # Gunanya untuk menentukan folder utama tempat file config.py berada.
LOGO_PATH = BASE_DIR / "logo_adzkia.png"  # Gunanya untuk menentukan lokasi file logo Universitas Adzkia.
BG_PATH = BASE_DIR / "bg_kampus.png"  # Gunanya untuk menentukan lokasi gambar background halaman awal.

BULAN_MAP = {  # Gunanya untuk mengubah nomor bulan menjadi nama bulan Indonesia.
    1: "Januari",  # Nomor 1 berarti Januari.
    2: "Februari",  # Nomor 2 berarti Februari.
    3: "Maret",  # Nomor 3 berarti Maret.
    4: "April",  # Nomor 4 berarti April.
    5: "Mei",  # Nomor 5 berarti Mei.
    6: "Juni",  # Nomor 6 berarti Juni.
    7: "Juli",  # Nomor 7 berarti Juli.
    8: "Agustus",  # Nomor 8 berarti Agustus.
    9: "September",  # Nomor 9 berarti September.
    10: "Oktober",  # Nomor 10 berarti Oktober.
    11: "November",  # Nomor 11 berarti November.
    12: "Desember",  # Nomor 12 berarti Desember.
}

BULAN_AKTIF = [6, 7, 8]  # Gunanya untuk membatasi analisis hanya pada bulan aktif PMB, yaitu Juni, Juli, dan Agustus.
TAHUN_AWAL_DEFAULT = 2021  # Gunanya untuk menentukan batas awal data historis yang digunakan dalam penelitian.

ORDER_FINAL = (0, 1, 2)  # Gunanya untuk menyimpan parameter SARIMA non-musiman: p=0, d=1, q=2.
SEASONAL_ORDER_FINAL = (1, 0, 0, 3)  # Gunanya untuk menyimpan parameter musiman SARIMA: P=1, D=0, Q=0, s=3.

CANDIDATE_MODELS = [  # Gunanya untuk menyimpan beberapa kandidat model SARIMA yang dibandingkan saat evaluasi.
    ((0, 1, 0), (1, 0, 0, 3)),  # Kandidat model pertama.
    ((0, 1, 2), (1, 0, 0, 3)),  # Kandidat model kedua sekaligus model final yang digunakan.
    ((1, 1, 2), (1, 0, 0, 3)),  # Kandidat model ketiga.
    ((2, 1, 0), (1, 0, 0, 3)),  # Kandidat model keempat.
    ((2, 1, 1), (1, 0, 0, 3)),  # Kandidat model kelima.
]
