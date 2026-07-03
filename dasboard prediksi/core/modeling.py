import numpy as np  # Gunanya untuk perhitungan angka, array, dan pembulatan prediksi.
import pandas as pd  # Gunanya untuk membuat tabel hasil evaluasi dan prediksi.
from sklearn.metrics import mean_absolute_error, mean_squared_error  # Gunanya untuk menghitung MAE dan MSE.
from statsmodels.stats.diagnostic import acorr_ljungbox  # Gunanya untuk uji residual Ljung-Box.
from statsmodels.tsa.stattools import adfuller  # Gunanya untuk uji stasioneritas ADF.
from statsmodels.tsa.statespace.sarimax import SARIMAX  # Gunanya untuk membangun model SARIMA/SARIMAX.

from config import BULAN_AKTIF, BULAN_MAP, CANDIDATE_MODELS, ORDER_FINAL, SEASONAL_ORDER_FINAL  # Gunanya mengambil konfigurasi model dan bulan aktif.
from core.utils import hitung_mape  # Gunanya menghitung MAPE.


def uji_adf_ringkas(series, nama_data):  # Fungsi ini menjalankan uji ADF secara ringkas.
    series = pd.Series(series).dropna()  # Gunanya memastikan data berbentuk Series dan menghapus nilai kosong.
    if len(series) < 4 or series.nunique() <= 1:  # Gunanya mengecek apakah data cukup untuk uji ADF.
        return {"data": nama_data, "adf_statistic": np.nan, "p_value": np.nan, "kesimpulan": "Data tidak cukup untuk uji ADF"}  # Jika tidak cukup, tampilkan keterangan.
    try:  # Gunanya mencegah aplikasi berhenti jika uji ADF gagal.
        hasil = adfuller(series, autolag="AIC")  # Menjalankan uji ADF dengan pemilihan lag otomatis AIC.
        p_value = hasil[1]  # Mengambil nilai p-value dari hasil ADF.
        return {"data": nama_data, "adf_statistic": round(hasil[0], 4), "p_value": p_value, "kesimpulan": "Stasioner" if p_value < 0.05 else "Belum stasioner"}  # Menentukan kesimpulan ADF.
    except Exception:  # Jika proses ADF error.
        return {"data": nama_data, "adf_statistic": np.nan, "p_value": np.nan, "kesimpulan": "Uji ADF gagal dijalankan"}  # Mengembalikan keterangan gagal.


def buat_uji_adf(y):  # Fungsi ini membuat tabel hasil uji ADF sebelum dan sesudah differencing.
    hasil = []  # Gunanya menampung hasil uji ADF.
    hasil.append(uji_adf_ringkas(y, "Data awal"))  # Menguji data awal.
    y_diff = pd.Series(y).diff().dropna()  # Gunanya membuat differencing pertama agar data lebih stasioner.
    hasil.append(uji_adf_ringkas(y_diff, "Differencing pertama"))  # Menguji data setelah differencing pertama.
    return pd.DataFrame(hasil)  # Mengembalikan hasil dalam bentuk tabel.


def evaluasi_kandidat_model(train, test):  # Fungsi ini membandingkan beberapa kandidat model SARIMA.
    rows = []  # Gunanya menampung hasil evaluasi setiap kandidat model.
    for order, seasonal_order in CANDIDATE_MODELS:  # Mengulang setiap kandidat model.
        try:  # Gunanya agar jika satu model gagal, model lain tetap dicoba.
            model = SARIMAX(train, order=order, seasonal_order=seasonal_order, enforce_stationarity=False, enforce_invertibility=False)  # Membuat model SARIMA pada data training.
            fit_model = model.fit(disp=False)  # Melatih model tanpa menampilkan proses detail.
            pred = fit_model.get_forecast(steps=len(test)).predicted_mean  # Membuat prediksi sepanjang data testing.
            pred = np.maximum(np.asarray(pred, dtype=float), 0)  # Gunanya memastikan prediksi tidak bernilai negatif.
            mae = mean_absolute_error(test, pred)  # Menghitung MAE.
            mse = mean_squared_error(test, pred)  # Menghitung MSE.
            rmse = np.sqrt(mse)  # Menghitung RMSE.
            mape = hitung_mape(test, pred)  # Menghitung MAPE.
            rows.append({"model_sarima": f"SARIMA{order}{seasonal_order}", "AIC": round(fit_model.aic, 2), "BIC": round(fit_model.bic, 2), "MAE": round(mae, 2), "MSE": round(mse, 2), "RMSE": round(rmse, 2), "MAPE (%)": round(mape, 2), "status": "Berhasil"})  # Menyimpan hasil model yang berhasil.
        except Exception as error:  # Jika model gagal dijalankan.
            rows.append({"model_sarima": f"SARIMA{order}{seasonal_order}", "AIC": np.nan, "BIC": np.nan, "MAE": np.nan, "MSE": np.nan, "RMSE": np.nan, "MAPE (%)": np.nan, "status": f"Gagal: {error}"})  # Menyimpan keterangan error.
    return pd.DataFrame(rows)  # Mengembalikan tabel kandidat model.


def buat_diagnostik_residual(fit_model):  # Fungsi ini membuat uji residual model.
    try:  # Gunanya mencegah error jika residual tidak cukup.
        residual = pd.Series(fit_model.resid).dropna()  # Mengambil residual model dan membuang nilai kosong.
        if len(residual) < 3:  # Jika residual terlalu sedikit.
            return pd.DataFrame()  # Mengembalikan tabel kosong.
        lag = min(3, len(residual) - 1)  # Menentukan lag uji Ljung-Box.
        hasil = acorr_ljungbox(residual, lags=[lag], return_df=True).reset_index()  # Menjalankan uji Ljung-Box.
        hasil = hasil.rename(columns={"index": "lag", "lb_stat": "lb_statistic", "lb_pvalue": "p_value"})  # Merapikan nama kolom.
        hasil["kesimpulan"] = np.where(hasil["p_value"] > 0.05, "Residual acak", "Residual masih memiliki autokorelasi")  # Menentukan kesimpulan residual.
        return hasil  # Mengembalikan tabel diagnostik residual.
    except Exception:  # Jika uji residual gagal.
        return pd.DataFrame()  # Mengembalikan tabel kosong.


def buat_model_sarima(monthly_data, tahun_prediksi):  # Fungsi utama untuk training, evaluasi, dan prediksi total pendaftar.
    if monthly_data.empty or len(monthly_data) < 6:  # Gunanya mengecek apakah data cukup untuk model.
        return {"evaluasi_model": pd.DataFrame(), "evaluasi_detail": pd.DataFrame(), "hasil_prediksi": pd.DataFrame(), "uji_adf": pd.DataFrame(), "kandidat_model": pd.DataFrame(), "diagnostik_residual": pd.DataFrame()}  # Jika tidak cukup, hasil dibuat kosong.

    y = monthly_data["jumlah_pendaftar"].astype(float).copy()  # Mengambil jumlah pendaftar sebagai data time series.
    y.index = monthly_data["periode_ke"].astype(int)  # Menjadikan periode_ke sebagai index waktu sederhana.
    split_index = int(len(y) * 0.8)  # Gunanya membagi data 80% training dan 20% testing.
    split_index = max(1, min(split_index, len(y) - 1))  # Gunanya memastikan data training dan testing tetap ada.
    train = y.iloc[:split_index]  # Data training untuk melatih model.
    test = y.iloc[split_index:]  # Data testing untuk menguji model.

    uji_adf = buat_uji_adf(y)  # Membuat tabel uji stasioneritas.
    kandidat_model = evaluasi_kandidat_model(train, test)  # Membuat tabel kandidat model.

    try:  # Gunanya menjalankan model utama dan mencegah aplikasi berhenti jika ada error.
        model_train = SARIMAX(train, order=ORDER_FINAL, seasonal_order=SEASONAL_ORDER_FINAL, enforce_stationarity=False, enforce_invertibility=False)  # Membuat model SARIMA final pada data training.
        fit_train = model_train.fit(disp=False)  # Melatih model SARIMA final.
        pred_test = fit_train.get_forecast(steps=len(test)).predicted_mean  # Memprediksi data testing.
        pred_test = np.maximum(np.asarray(pred_test, dtype=float), 0)  # Membuat prediksi tidak negatif.
        mae = mean_absolute_error(test, pred_test)  # Menghitung MAE model final.
        mse = mean_squared_error(test, pred_test)  # Menghitung MSE model final.
        rmse = np.sqrt(mse)  # Menghitung RMSE model final.
        mape = hitung_mape(test, pred_test)  # Menghitung MAPE model final.
        test_values = test.to_numpy(dtype=float)  # Mengubah data testing menjadi array.
        error = test_values - pred_test  # Menghitung selisih aktual dan prediksi.
        absolute_error = np.abs(error)  # Menghitung error absolut.
        squared_error = error ** 2  # Menghitung error kuadrat.
        ape = np.zeros_like(test_values, dtype=float)  # Menyiapkan kolom APE.
        mask = test_values != 0  # Menghindari pembagian dengan nol.
        ape[mask] = absolute_error[mask] / test_values[mask] * 100  # Menghitung APE per periode.
        evaluasi_detail = pd.DataFrame({"periode": monthly_data["periode"].iloc[split_index:].values, "aktual": test_values.astype(int), "prediksi": np.round(pred_test, 2), "error": np.round(error, 2), "absolute_error": np.round(absolute_error, 2), "squared_error": np.round(squared_error, 2), "ape_persen": np.round(ape, 2)})  # Membuat tabel detail evaluasi.
        evaluasi_model = pd.DataFrame({"metrik": ["MAE", "MSE", "RMSE", "MAPE"], "nilai": [round(mae, 2), round(mse, 2), round(rmse, 2), round(mape, 2)], "keterangan": ["Rata-rata kesalahan absolut", "Rata-rata kuadrat kesalahan", "Akar dari MSE", "Rata-rata kesalahan dalam persentase"]})  # Membuat tabel ringkasan evaluasi.
        diagnostik_residual = buat_diagnostik_residual(fit_train)  # Membuat diagnostik residual.
        model_full = SARIMAX(y, order=ORDER_FINAL, seasonal_order=SEASONAL_ORDER_FINAL, enforce_stationarity=False, enforce_invertibility=False)  # Membuat model dengan seluruh data historis.
        fit_full = model_full.fit(disp=False)  # Melatih model menggunakan seluruh data historis.
        forecast_next = fit_full.get_forecast(steps=3).predicted_mean  # Memprediksi 3 bulan aktif tahun berikutnya.
        forecast_next = np.maximum(np.asarray(forecast_next, dtype=float), 0)  # Membuat hasil prediksi tidak negatif.
    except Exception:  # Jika model SARIMA gagal.
        forecast_next = np.asarray(y.tail(3), dtype=float)  # Menggunakan 3 data terakhir sebagai fallback.
        evaluasi_detail = pd.DataFrame()  # Detail evaluasi dikosongkan saat fallback.
        evaluasi_model = pd.DataFrame()  # Ringkasan evaluasi dikosongkan saat fallback.
        diagnostik_residual = pd.DataFrame()  # Diagnostik residual dikosongkan saat fallback.

    hasil_prediksi = pd.DataFrame({"periode": [f"Juni {tahun_prediksi}", f"Juli {tahun_prediksi}", f"Agustus {tahun_prediksi}"], "prediksi_jumlah_pendaftar": np.round(forecast_next).astype(int)})  # Membuat tabel prediksi tahun berikutnya.
    hasil_prediksi["total_prediksi_tahun_depan"] = hasil_prediksi["prediksi_jumlah_pendaftar"].sum()  # Menambahkan total prediksi dalam satu tahun PMB aktif.

    return {"evaluasi_model": evaluasi_model, "evaluasi_detail": evaluasi_detail, "hasil_prediksi": hasil_prediksi, "uji_adf": uji_adf, "kandidat_model": kandidat_model, "diagnostik_residual": diagnostik_residual}  # Mengembalikan seluruh hasil model.


def buat_forecast_prodi(df_aktif, tahun_awal, tahun_akhir, tahun_prediksi):  # Fungsi ini membuat prediksi untuk setiap program studi.
    if df_aktif.empty:  # Jika data aktif kosong.
        return pd.DataFrame()  # Mengembalikan tabel kosong.
    tahun_list = list(range(tahun_awal, tahun_akhir + 1))  # Membuat daftar tahun historis.
    prodi_list = sorted(df_aktif["program_studi"].dropna().unique())  # Membuat daftar program studi unik.
    grid = pd.MultiIndex.from_product([prodi_list, tahun_list, BULAN_AKTIF], names=["program_studi", "tahun", "bulan"]).to_frame(index=False)  # Membuat kerangka lengkap prodi-tahun-bulan.
    grid["bulan_nama"] = grid["bulan"].map(BULAN_MAP)  # Mengubah nomor bulan menjadi nama bulan.
    hitung_prodi = df_aktif.groupby(["program_studi", "tahun", "bulan"]).size().reset_index(name="jumlah_pendaftar")  # Menghitung pendaftar per prodi per bulan.
    prodi_monthly = grid.merge(hitung_prodi, on=["program_studi", "tahun", "bulan"], how="left")  # Menggabungkan grid dengan data hitungan.
    prodi_monthly["jumlah_pendaftar"] = prodi_monthly["jumlah_pendaftar"].fillna(0)  # Mengisi data kosong dengan nol.
    prodi_monthly = prodi_monthly.sort_values(["program_studi", "tahun", "bulan"])  # Mengurutkan data agar time series rapi.
    rows = []  # Menampung hasil prediksi per prodi.
    periode_prediksi = [f"Juni {tahun_prediksi}", f"Juli {tahun_prediksi}", f"Agustus {tahun_prediksi}"]  # Membuat label periode prediksi.

    for prodi in prodi_list:  # Mengulang setiap program studi.
        data_p = prodi_monthly[prodi_monthly["program_studi"] == prodi].copy()  # Mengambil data satu prodi.
        series_p = data_p["jumlah_pendaftar"].astype(float)  # Mengambil jumlah pendaftar sebagai series.
        series_p.index = range(1, len(series_p) + 1)  # Membuat index waktu sederhana.
        try:  # Gunanya mencegah error pada prodi dengan data terlalu sedikit.
            if series_p.sum() >= 10 and len(series_p) >= 12:  # Jika data prodi cukup banyak.
                model_p = SARIMAX(series_p, order=ORDER_FINAL, seasonal_order=SEASONAL_ORDER_FINAL, enforce_stationarity=False, enforce_invertibility=False)  # Membuat model SARIMA per prodi.
                fit_p = model_p.fit(disp=False)  # Melatih model per prodi.
                pred_p = fit_p.get_forecast(steps=3).predicted_mean  # Membuat prediksi 3 bulan berikutnya.
                pred_p = np.maximum(np.asarray(pred_p, dtype=float), 0)  # Membuat prediksi tidak negatif.
                metode = "SARIMA per program studi"  # Menyimpan nama metode.
            else:  # Jika data prodi terlalu sedikit.
                pred_p = np.asarray(series_p.tail(3), dtype=float)  # Menggunakan data historis terakhir.
                metode = "Data historis terakhir"  # Menyimpan nama metode fallback.
        except Exception:  # Jika model per prodi gagal.
            pred_p = np.asarray(series_p.tail(3), dtype=float)  # Menggunakan data historis terakhir.
            metode = "Data historis terakhir"  # Menyimpan nama metode fallback.
        for periode, nilai in zip(periode_prediksi, pred_p):  # Menggabungkan periode dan nilai prediksi.
            rows.append({"program_studi": prodi, "periode": periode, "prediksi_jumlah_pendaftar": int(round(max(float(nilai), 0))), "metode": metode})  # Menyimpan hasil prediksi prodi.

    return pd.DataFrame(rows)  # Mengembalikan tabel prediksi per prodi.
