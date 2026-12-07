import serial

PORT = "COM7"
BAUD = 115200

try:
    with serial.Serial(PORT, BAUD, timeout=3) as ser:
        print(f"Terhubung ke {PORT}. Tekan Ctrl+C untuk berhenti.\n")
        while True:
            baris = ser.readline().decode("utf-8", errors="ignore").strip()
            if not baris:
                continue                      # tidak ada data, tunggu lagi
            if baris == "ERR":
                print("Sensor gagal dibaca")
                continue
            try:
                suhu, lembap = map(float, baris.split(","))
            except ValueError:
                print("Baris tidak dikenali:", baris)
                continue
            print(f"Suhu {suhu} °C | Kelembapan {lembap} %")
except serial.SerialException as e:
    print("Gagal membuka port:", e)
    print("Cek: Serial Monitor sudah ditutup? Nomor COM benar?")
except KeyboardInterrupt:
    print("\nDihentikan.")