import html
from pathlib import Path
import pandas as pd
import streamlit as st

STATUS_STYLE = {
    "Dingin": {
        "ink": "#60a5fa",
        "bg": "rgba(96, 165, 250, 0.12)",
        "border": "rgba(96, 165, 250, 0.24)",
        "desc": "Suhu ruang berada di bawah zona netral",
    },
    "Nyaman": {
        "ink": "#4cc38a",
        "bg": "rgba(76, 195, 138, 0.12)",
        "border": "rgba(76, 195, 138, 0.24)",
        "desc": "Kondisi termal seimbang untuk aktivitas ruang",
    },
    "Panas": {
        "ink": "#e5484d",
        "bg": "rgba(229, 72, 77, 0.14)",
        "border": "rgba(229, 72, 77, 0.26)",
        "desc": "Suhu dan kelembapan cenderung terasa gerah",
    },
}

KELAS_URUTAN = ["Dingin", "Nyaman", "Panas"]

ICON_THERMOMETER = (
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" '
    'stroke="#85858b" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M14 4v10.54a4 4 0 1 1-4 0V4a2 2 0 0 1 4 0Z"/></svg>'
)

ICON_DROPLET = (
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" '
    'stroke="#85858b" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M12 2.69l5.66 5.66a8 8 0 1 1-11.31 0z"/></svg>'
)

ICON_ALERT = (
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" '
    'stroke="#fbbf24" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
    '<circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/>'
    '<line x1="12" y1="16" x2="12.01" y2="16"/></svg>'
)


def muat_css(nama_file: str = "styles.css") -> None:
    """Baca file CSS lokal dan sisipkan ke halaman Streamlit."""
    css_path = Path(__file__).with_name(nama_file)
    css = css_path.read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def render_sidebar_brand() -> None:
    st.markdown(
        '<div class="sb-brand">'
        '<p class="sb-brand-title">Panel Kontrol</p>'
        '<p class="sb-brand-meta">RF · 115200 bps</p>'
        '</div>',
        unsafe_allow_html=True,
    )


def render_sidebar_section(judul: str) -> None:
    st.markdown(f'<p class="sb-section">{html.escape(judul)}</p>', unsafe_allow_html=True)


def render_header(status_teks: str, dot_warna: str) -> None:
    aman_status = html.escape(status_teks)
    st.markdown(
        f'<div class="app-header">'
        f'<div>'
        f'<h1 class="app-title">Klasifikasi Kenyamanan Termal</h1>'
        f'<p class="app-subtitle">Model Random Forest &middot; Sensor DHT11 ESP32</p>'
        f'</div>'
        f'<div class="telemetry-pill">'
        f'<span class="telemetry-dot" style="background:{dot_warna};"></span>'
        f'<span>{aman_status}</span>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def render_kpi_strip(
    suhu: float,
    lembap: float,
    label: str,
    proba: dict,
    sumber_label: str,
    rentang_suhu: tuple[float, float],
) -> None:
    lo, hi = rentang_suhu
    st_cfg = STATUS_STYLE[label]
    keyakinan_max = proba[label]
    if lo <= suhu <= hi:
        meta_suhu = f"Dalam rentang latih ({lo:.1f}–{hi:.1f} °C)"
    else:
        meta_suhu = f"Di luar rentang latih ({lo:.1f}–{hi:.1f} °C)"

    st.markdown(
        f'<div class="kpi-grid">'
        f'<div class="inst-card">'
        f'<div class="inst-label-row">'
        f'<p class="inst-label">Prediksi kenyamanan</p>'
        f'<span class="inst-tag" style="color:{st_cfg["ink"]};background:{st_cfg["bg"]};border:1px solid {st_cfg["border"]};">'
        f'Keyakinan {keyakinan_max:.0%}</span>'
        f'</div>'
        f'<p class="inst-status-value">'
        f'<span class="inst-status-dot" style="background:{st_cfg["ink"]};"></span>'
        f'<span>{html.escape(label)}</span>'
        f'</p>'
        f'<p class="inst-meta">{html.escape(st_cfg["desc"])}</p>'
        f'</div>'
        f'<div class="inst-card">'
        f'<div class="inst-label-row">'
        f'<p class="inst-label">Suhu udara</p>'
        f'{ICON_THERMOMETER}'
        f'</div>'
        f'<p class="inst-figure">{suhu:.1f}<span class="inst-unit">°C</span></p>'
        f'<p class="inst-meta">{meta_suhu}</p>'
        f'</div>'
        f'<div class="inst-card">'
        f'<div class="inst-label-row">'
        f'<p class="inst-label">Kelembapan</p>'
        f'{ICON_DROPLET}'
        f'</div>'
        f'<p class="inst-figure">{lembap:.1f}<span class="inst-unit">%RH</span></p>'
        f'<p class="inst-meta">Sumber: {html.escape(sumber_label)}</p>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    if not (lo <= suhu <= hi):
        st.markdown(
            f'<div class="notice-bar">'
            f'{ICON_ALERT}'
            f'<span>Suhu terbaca berada di luar rentang data latih ({lo:.1f}–{hi:.1f} °C), keandalan klasifikasi menurun</span>'
            f'</div>',
            unsafe_allow_html=True,
        )


def render_probabilitas(
    label_aktif: str,
    proba: dict,
    negara: str,
    pendinginan: str,
    jumlah_sampel: int | None = None,
) -> None:
    st_cfg = STATUS_STYLE[label_aktif]
    baris_html = []
    for nama in KELAS_URUTAN:
        nilai = proba.get(nama, 0.0)
        aktif = nama == label_aktif
        cls_aktif = " active" if aktif else ""
        warna_bar = st_cfg["ink"] if aktif else "#3f3f46"
        baris_html.append(
            f'<div>'
            f'<div class="prob-row-top">'
            f'<span class="prob-name{cls_aktif}">{nama}</span>'
            f'<span class="prob-pct{cls_aktif}">{nilai:.0%}</span>'
            f'</div>'
            f'<div class="prob-track">'
            f'<div class="prob-fill" style="width:{nilai * 100:.1f}%;background:{warna_bar};"></div>'
            f'</div>'
            f'</div>'
        )

    info_kanan = f"{jumlah_sampel}/60 sampel" if jumlah_sampel is not None else "Mode simulasi"
    st.markdown(
        f'<div class="panel-card">'
        f'<div class="panel-head">'
        f'<p class="panel-title">Distribusi keyakinan model</p>'
        f'<p class="panel-meta">3 kelas</p>'
        f'</div>'
        f'<div class="prob-list">{"".join(baris_html)}</div>'
        f'<div class="prob-footer">'
        f'<span>{html.escape(negara)} &middot; {html.escape(pendinginan)}</span>'
        f'<span>{info_kanan}</span>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def render_info_manual(rentang_suhu: tuple[float, float]) -> None:
    lo, hi = rentang_suhu
    st.markdown(
        f'<div class="panel-card">'
        f'<div class="panel-head">'
        f'<p class="panel-title">Parameter pengujian</p>'
        f'<p class="panel-meta">Mode manual</p>'
        f'</div>'
        f'<p class="empty-desc" style="margin-bottom:12px;">'
        f'Mode simulasi mengevaluasi model Random Forest secara langsung dari nilai geser suhu dan kelembapan tanpa membaca port serial ESP32.'
        f'</p>'
        f'<div class="prob-footer" style="margin-top:12px;">'
        f'<span>Rentang latih suhu: {lo:.1f}–{hi:.1f} °C</span>'
        f'<span>Baud sensor: 115200 bps</span>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def render_empty_card(judul: str, deskripsi: str) -> None:
    st.markdown(
        f'<div class="empty-card">'
        f'<p class="empty-title">{html.escape(judul)}</p>'
        f'<p class="empty-desc">{html.escape(deskripsi)}</p>'
        f'</div>',
        unsafe_allow_html=True,
    )


def _spec_plotter_tunggal(records, urutan_waktu, field_y, satuan, warna_garis, tinggi):
    return {
        "height": tinggi,
        "background": "transparent",
        "padding": {"left": 4, "right": 8, "top": 6, "bottom": 4},
        "data": {"values": records},
        "mark": {
            "type": "line",
            "interpolate": "monotone",
            "strokeWidth": 2,
            "color": warna_garis,
            "point": len(records) < 2,
        },
        "encoding": {
            "x": {
                "field": "waktu",
                "type": "ordinal",
                "sort": urutan_waktu,
                "title": None,
                "axis": {
                    "labelFont": "IBM Plex Mono, monospace",
                    "labelFontSize": 11,
                    "labelColor": "#85858b",
                    "labelAngle": 0,
                    "labelOverlap": "greedy",
                    "domainColor": "rgba(237,237,237,0.12)",
                    "tickColor": "rgba(237,237,237,0.12)",
                    "grid": False,
                },
            },
            "y": {
                "field": field_y,
                "type": "quantitative",
                "title": None,
                "scale": {"zero": False, "padding": 6},
                "axis": {
                    "labelFont": "IBM Plex Mono, monospace",
                    "labelFontSize": 11,
                    "labelColor": "#85858b",
                    "domain": False,
                    "ticks": False,
                    "gridColor": "rgba(237,237,237,0.06)",
                },
            },
            "tooltip": [
                {"field": "waktu", "type": "ordinal", "title": "Waktu"},
                {"field": field_y, "type": "quantitative", "format": ".1f", "title": satuan},
            ],
        },
        "config": {"view": {"stroke": "transparent"}},
    }


def render_grafik_riwayat(riwayat: list[dict]) -> None:
    df = pd.DataFrame(riwayat)
    records = df.to_dict(orient="records")
    urutan_waktu = df["waktu"].tolist()
    suhu_akhir = riwayat[-1]["Suhu (°C)"]
    lembap_akhir = riwayat[-1]["Kelembapan (%RH)"]

    with st.container(border=True):
        st.markdown(
            f'<div class="panel-head" style="margin-bottom:12px;">'
            f'<p class="panel-title">Serial plotter sensor</p>'
            f'<p class="panel-meta">{len(riwayat)} titik terakhir &middot; interval 1 dtk</p>'
            f'</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            f'<div class="subplot-head first">'
            f'<p class="subplot-label"><span class="subplot-dot" style="background:#2dd4bf;"></span>Suhu udara (°C)</p>'
            f'<p class="subplot-val">{suhu_akhir:.1f} °C</p>'
            f'</div>',
            unsafe_allow_html=True,
        )
        st.vega_lite_chart(
            _spec_plotter_tunggal(records, urutan_waktu, "Suhu (°C)", "Suhu (°C)", "#2dd4bf", 168),
            use_container_width=True,
        )

        st.markdown(
            f'<div class="subplot-head">'
            f'<p class="subplot-label"><span class="subplot-dot" style="background:#94a3b8;"></span>Kelembapan (%RH)</p>'
            f'<p class="subplot-val">{lembap_akhir:.1f} %RH</p>'
            f'</div>',
            unsafe_allow_html=True,
        )
        st.vega_lite_chart(
            _spec_plotter_tunggal(records, urutan_waktu, "Kelembapan (%RH)", "Kelembapan (%RH)", "#94a3b8", 152),
            use_container_width=True,
        )
