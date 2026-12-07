import time
import joblib
import pandas as pd
import serial
from serial.tools import list_ports
import streamlit as st

from ui_components import (
    muat_css,
    render_empty_card,
    render_grafik_riwayat,
    render_header,
    render_info_manual,
    render_kpi_strip,
    render_probabilitas,
    render_sidebar_brand,
    render_sidebar_section,
)

st.set_page_config(
    page_title="Kenyamanan Termal",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)
muat_css()


@st.cache_resource
def muat_model():
    return joblib.load("model_rf_kenyamanan_termal.joblib")


@st.cache_resource
def _slot_serial():
    return {"ser": None, "port": None, "baud": None}


def tutup_serial():
    slot = _slot_serial()
    if slot["ser"] is not None:
        try:
            if slot["ser"].is_open:
                slot["ser"].close()
        except (serial.SerialException, OSError):
            pass
        slot["ser"] = None
        slot["port"] = None
        slot["baud"] = None


def buka_serial(port, baud):
    slot = _slot_serial()
    if slot["ser"] is not None:
        try:
            if slot["port"] == port and slot["baud"] == baud and slot["ser"].is_open:
                return slot["ser"]
        except (serial.SerialException, OSError):
            pass
        tutup_serial()
    ser = serial.Serial(port, baud, timeout=0.2, dsrdtr=False, rtscts=False)
    slot["ser"] = ser
    slot["port"] = port
    slot["baud"] = baud
    return ser


def daftar_port_serial():
    """Kembalikan daftar (device, label) port serial COM yang terdeteksi."""
    ports = sorted(list_ports.comports(), key=lambda p: p.device)
    hasil = []
    for p in ports:
        ket = (p.description or "").strip()
        if not ket or ket.lower() == "n/a":
            label = p.device
        elif p.device in ket:
            label = ket
        else:
            label = f"{p.device} - {ket}"
        hasil.append((p.device, label))
    return hasil


def baca_terbaru(ser):
    """Ambil pembacaan valid paling baru dari buffer serial."""
    terakhir = None
    while ser.in_waiting:
        baris = ser.readline().decode("utf-8", errors="ignore").strip()
        try:
            s, h = map(float, baris.split(","))
            terakhir = (s, h)
        except ValueError:
            pass
    return terakhir


def baca_dengan_reconnect(port, baud=115200):
    """Baca data serial terbaru dan pulihkan koneksi otomatis jika handle sempat putus."""
    try:
        ser = buka_serial(port, baud)
        return baca_terbaru(ser), None
    except (serial.SerialException, OSError) as err_awal:
        tutup_serial()
        time.sleep(0.15)
        try:
            ser = buka_serial(port, baud)
            return baca_terbaru(ser), None
        except (serial.SerialException, OSError) as err_ulang:
            tutup_serial()
            return None, err_ulang or err_awal


paket = muat_model()
model = paket["model"]
label_map = paket["label_map"]
rentang_suhu = paket["rentang"]["temperature_c"]

if "riwayat" not in st.session_state:
    st.session_state.riwayat = []


def prediksi(suhu, lembap, negara, pendinginan):
    x = pd.DataFrame([{
        "temperature_c": suhu,
        "humidity_rh": lembap,
        "country": negara,
        "cooling_strategy": pendinginan,
    }])
    proba = model.predict_proba(x)[0]
    kelas = model.classes_[proba.argmax()]
    return label_map[kelas], {label_map[c]: float(p) for c, p in zip(model.classes_, proba)}


# ---------------- Sidebar ----------------
with st.sidebar:
    render_sidebar_brand()
    mode = st.radio("Sumber data", ["Sensor ESP32", "Input manual"])
    negara = st.selectbox("Negara", paket["kategori"]["country"])
    pendinginan = st.selectbox("Strategi pendinginan", paket["kategori"]["cooling_strategy"])

    port = ""
    if mode == "Sensor ESP32":
        render_sidebar_section("Koneksi serial")
        port_list = daftar_port_serial()
        col_port, col_ref = st.columns([2.6, 1.2], vertical_alignment="bottom")
        with col_ref:
            st.button("Segarkan", help="Muat ulang daftar port COM", use_container_width=True)
        if port_list:
            opsi_port = [dev for dev, _ in port_list] + ["__manual__"]
            label_port = dict(port_list)
            label_port["__manual__"] = "Input manual..."
            with col_port:
                pilihan = st.selectbox(
                    "Port serial",
                    opsi_port,
                    format_func=lambda p: label_port.get(p, p),
                    key="selector_port_serial",
                )
            if pilihan == "__manual__":
                port = st.text_input("Port serial manual", "COM7").strip()
            else:
                port = pilihan
        else:
            with col_port:
                st.caption("Tidak ada port COM terdeteksi")
            port = st.text_input("Port serial manual", "COM7").strip()
    else:
        render_sidebar_section("Simulasi sensor")
        suhu_m = st.slider("Suhu (°C)", 15.0, 40.0, 28.0, 0.1)
        lembap_m = st.slider("Kelembapan (%RH)", 20.0, 100.0, 65.0, 1.0)


# ---------------- Isi utama ----------------
if mode == "Input manual":
    tutup_serial()
    render_header("Input manual aktif", "#2dd4bf")
    label, proba = prediksi(suhu_m, lembap_m, negara, pendinginan)
    render_kpi_strip(suhu_m, lembap_m, label, proba, "Simulasi manual", rentang_suhu)

    col_info, col_prob = st.columns([1.4, 1], gap="medium")
    with col_info:
        render_info_manual(rentang_suhu)
    with col_prob:
        render_probabilitas(label, proba, negara, pendinginan)
else:
    if not port:
        render_header("Port belum dipilih", "#85858b")
        render_empty_card(
            "Pilih port serial terlebih dahulu",
            "Pilih port COM ESP32 pada panel kontrol di sebelah kiri atau masukkan nama port secara manual",
        )
        st.stop()

    if st.session_state.get("port_aktif") != port:
        st.session_state.port_aktif = port
        st.session_state.pop("terakhir", None)
        st.session_state.pop("waktu_terakhir", None)
        st.session_state.riwayat = []

    @st.fragment(run_every=1)
    def panel_sensor():
        data, err = baca_dengan_reconnect(port, 115200)
        if err is not None:
            render_header(f"{port} terputus", "#e5484d")
            render_empty_card(
                f"Koneksi serial {port} terputus",
                f"Detail: {err}. Pastikan Serial Monitor Arduino sudah ditutup dan kabel USB terhubung. Dashboard akan mencoba terhubung ulang otomatis tiap 2 detik",
            )
            return

        if data:
            waktu_kini = time.strftime("%H:%M:%S")
            st.session_state.terakhir = data
            st.session_state.waktu_terakhir = waktu_kini
            st.session_state.riwayat.append(
                {"waktu": waktu_kini, "Suhu (°C)": data[0], "Kelembapan (%RH)": data[1]}
            )
            st.session_state.riwayat = st.session_state.riwayat[-60:]

        if "terakhir" not in st.session_state:
            render_header(f"{port} terhubung", "#2dd4bf")
            render_empty_card(
                f"Menunggu pembacaan awal dari ESP32 pada {port}",
                "Port serial terbuka pada 115200 bps dan menunggu baris data suhu serta kelembapan pertama",
            )
            return

        suhu, lembap = st.session_state.terakhir
        waktu_label = st.session_state.get("waktu_terakhir", "-")
        render_header(f"{port} · diperbarui {waktu_label}", "#4cc38a")

        label, proba = prediksi(suhu, lembap, negara, pendinginan)
        render_kpi_strip(suhu, lembap, label, proba, f"ESP32 ({port})", rentang_suhu)

        col_chart, col_prob = st.columns([2.05, 1], gap="medium")
        with col_chart:
            render_grafik_riwayat(st.session_state.riwayat)
        with col_prob:
            render_probabilitas(label, proba, negara, pendinginan, len(st.session_state.riwayat))

    panel_sensor()
