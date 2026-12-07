import joblib
import pandas as pd
import serial

PORT = "COM7"
BAUD = 115200

paket = joblib.load("model_rf_kenyamanan_termal.joblib")
model = paket["model"]
label_map = paket["label_map"]
rentang = paket["rentang"]

def pilih(nama, daftar):
    print(f"\nPilih {nama}:")
    for i, item in enumerate(daftar, 1):
        print(f"  {i}. {item}")
    return daftar[int(input("Nomor: ")) - 1]

negara = pilih("negara", paket["kategori"]["country"])
pendinginan = pilih("strategi pendinginan", paket["kategori"]["cooling_strategy"])
print(f"\nMemakai: {negara}, {pendinginan}. Tekan Ctrl+C untuk berhenti.\n")

def prediksi(suhu, lembap):
    x = pd.DataFrame([{
        "temperature_c": suhu, "humidity_rh": lembap,
        "country": negara, "cooling_strategy": pendinginan,
    }])
    proba = model.predict_proba(x)[0]
    kelas = model.classes_[proba.argmax()]
    return label_map[kelas], {label_map[c]: float(p) for c, p in zip(model.classes_, proba)}

try:
    with serial.Serial(PORT, BAUD, timeout=3) as ser:
        while True:
            baris = ser.readline().decode("utf-8", errors="ignore").strip()
            if not baris or baris == "ERR":
                continue
            try:
                suhu, lembap = map(float, baris.split(","))
            except ValueError:
                continue

            label, proba = prediksi(suhu, lembap)
            detail = " | ".join(f"{k} {v:.0%}" for k, v in proba.items())
            print(f"{suhu} °C, {lembap}% RH  ->  {label}   ({detail})")

            lo, hi = rentang["temperature_c"]
            if not (lo <= suhu <= hi):
                print(f"   ! Suhu di luar rentang data latih ({lo}-{hi} °C), hasil kurang andal")
except serial.SerialException as e:
    print("Gagal membuka port:", e)
except KeyboardInterrupt:
    print("\nDihentikan.")