# Dashboard Klasifikasi Kenyamanan Termal (ESP32 + DHT11 + Random Forest)

Aplikasi monitoring dan prediksi kenyamanan termal secara *real-time* menggunakan sensor **DHT11** yang terhubung ke **ESP32** melalui komunikasi Serial (USB), model **Random Forest** (`scikit-learn`), dan antarmuka web **Streamlit**.

## Fitur Utama
- **Pembacaan Sensor Real-Time**: Mengambil data suhu (°C) dan kelembapan (%) dari ESP32 + DHT11 via port Serial (`115200` baud).
- **Prediksi Kenyamanan Termal**: Klasifikasi otomatis menggunakan model Random Forest (`model_rf_kenyamanan_termal.joblib`) beserta probabilitas tiap kelas.
- **Mode Input Manual**: Tersedia juga mode simulasi/manual di dashboard jika belum menghubungkan perangkat keras.
- **Riwayat & Grafik**: Menampilkan KPI terkini dan grafik riwayat suhu, kelembapan, serta hasil prediksi.

## Struktur Proyek
- `dashboard.py` — Aplikasi utama Streamlit.
- `ui_components.py` & `styles.css` — Komponen tampilan dan styling dashboard.
- `model_rf_kenyamanan_termal.joblib` — Model Random Forest terlatih.
- `Training_RandomForest_Kenyamanan_Termal.ipynb` — Notebook proses pelatihan model.
- `Sensing_Layer_DHI11/Sensing_Layer_DHI11.ino` — Kode firmware ESP32 untuk membaca sensor DHT11.
- `baca_serial.py` — Script sederhana untuk menguji pembacaan data serial dari ESP32.
- `prediksi_serial.py` — Script CLI untuk menguji prediksi langsung dari data serial.
- `cek_kelayakan.py` & `cek_versi.py` — Script utilitas untuk mengecek environment dan versi library.

---

## Persyaratan Sistem
- **Python**: Disarankan Python 3.10 atau lebih baru.
- **Hardware (Opsional untuk mode serial)**:
  - Board ESP32 + Kabel USB data
  - Sensor DHT11 (pin `DATA` terhubung ke `GPIO 4`)
  - Arduino IDE (untuk mengunggah file `.ino` ke ESP32)

---

## Cara Pemasangan (Instalasi)

### 1. Clone Repositori
```bash
git clone https://github.com/farel-dev68/Klasifikasi-Kenyamanan-Thermal
```

### 2. Buat & Aktifkan Virtual Environment
**Windows (PowerShell / CMD):**
```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Library yang Dibutuhkan
Pastikan `scikit-learn` menggunakan versi `1.6.1` agar kompatibel dengan file model `.joblib`:
```bash
pip install pandas scikit-learn==1.6.1 joblib pyserial streamlit
```

### 4. Verifikasi Instalasi
Jalankan script pengecekan versi untuk memastikan semua library sudah terpasang dengan benar:
```bash
python cek_versi.py
```
Pastikan status semua library menunjukkan `[OK]`.

---

## Persiapan Hardware (ESP32 + DHT11)
1. Hubungkan pin **DATA** sensor DHT11 ke **GPIO 4** pada ESP32 (serta `VCC` ke 3.3V/5V dan `GND` ke GND).
2. Buka `Sensing_Layer_DHI11/Sensing_Layer_DHI11.ino` menggunakan Arduino IDE.
3. Pastikan library **DHT sensor library** (by Adafruit) sudah terinstal di Arduino IDE.
4. Pilih board ESP32 dan port COM yang sesuai, lalu **Upload**.
5. Format keluaran serial dari ESP32 adalah `<suhu>,<kelembapan>` (contoh: `28.0,65.0`) pada baud rate `115200`.

---

## Cara Menjalankan

### Menjalankan Dashboard Streamlit
```bash
streamlit run dashboard.py
```
Setelah berjalan, buka alamat yang muncul di terminal (biasanya `http://localhost:8501`).
- Pilih port COM ESP32 pada sidebar jika menggunakan sensor, atau gunakan mode input manual untuk pengujian tanpa sensor.
- *(Catatan: Tutup Serial Monitor Arduino IDE terlebih dahulu agar port COM tidak bentrok dengan Python.)*

### Pengujian via Terminal (Opsional)
- Uji pembacaan serial mentah:
  ```bash
  python baca_serial.py
  ```
- Uji prediksi langsung di terminal:
  ```bash
  python prediksi_serial.py
  ```
