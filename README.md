# Dashboard Keramaian Golfzon (Streamlit)

Dashboard ini membaca CSV/JSON dari `hasil_pipeline_golfzon_20261129.zip` dan menampilkan:

- ringkasan dataset simulasi dan cakupan label;
- evaluasi model pada hasil holdout;
- contoh prediksi tersimpan untuk metode utama dan model ML;
- ringkasan flag kualitas data.

Dashboard hanya membaca file laporan di dalam ZIP. Ia tidak memuat atau menjalankan berkas `.joblib`, dan prediksi yang ditampilkan bukan prediksi live. Untuk prediksi live, sambungkan aplikasi backend ke kontrak inference AE.

## Menjalankan di Windows

1. Ekstrak folder ini ke komputer.
2. Buka Command Prompt/PowerShell di folder tersebut. Python 3.12 direkomendasikan untuk lingkungan Windows yang digunakan pada proyek ini.
3. Instal dependensi:

   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

4. Jalankan aplikasi:

   ```powershell
   .\.venv\Scripts\python.exe -m streamlit run app.py
   ```

5. Di browser yang terbuka, unggah `hasil_pipeline_golfzon_20261129.zip` melalui panel kiri.

Jika belum punya ZIP, jalankan notebook Colab FINAL terbaru dan unduh paket hasil pipeline terlebih dahulu.

## Makna hasil

Target adalah jumlah unit berbeda yang terpakai pada satu slot tanggal-jam-fasilitas. Angka prediksi adalah perkiraan rata-rata unit terpakai; bukan peluang booking penuh dan bukan status ketersediaan. Data dan kapasitas dalam eksperimen berasal dari simulasi. Sistem booking tetap harus memeriksa jadwal aktual di database.
