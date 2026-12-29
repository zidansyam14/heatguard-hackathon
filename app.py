"""HeatGuard. Jalankan: streamlit run app.py

app.py      alur aplikasi: form, session_state, cuaca
logika.py   rumus bahaya kebakaran
tampilan.py warna, HTML, peta, grafik
"""
from datetime import datetime, timedelta, timezone

import pandas as pd
import requests
import streamlit as st

import tampilan as ui
from logika import hitung_indeks, tentukan_status

WIB = timezone(timedelta(hours=7))


@st.cache_data(ttl=600)
def ambil_cuaca(lat, lon):
    """Ambil suhu dan kelembapan terkini dari Open-Meteo (data model cuaca)."""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m",
        "timezone": "Asia/Jakarta",
    }
    respons = requests.get(url, params=params, timeout=10)
    respons.raise_for_status()
    return respons.json()["current"]


st.set_page_config(page_title="HeatGuard", page_icon="🔥", layout="wide")
ui.pasang_gaya()

# Data awal, disiapkan hanya sekali
if "laporan" not in st.session_state:
    st.session_state.laporan = pd.DataFrame({
        "Lokasi": ["Bogor Tengah", "Ciawi", "Tanah Sareal", "Megamendung"],
        "lat": [-6.5971, -6.7123, -6.5412, -6.6500],
        "lon": [106.8060, 106.8450, 106.7900, 106.9000],
        "Suhu": [38.5, 36.2, 34.8, 39.1],
        "Kelembapan": [40.0, 70.0, 65.0, 30.0],
        "Sumber": ["Simulated"] * 4,
        "Waktu": ["08:00", "08:15", "08:20", "08:25"],
    })

ui.kepala()
tab1, tab2, tab3 = st.tabs(["Map & reports", "Risk calculator", "Emergency guide"])


# ---------- TAB 1: PETA DAN LAPORAN ----------
with tab1:
    # 1. Pesan tempat dulu. Kode form jalan lebih awal, tapi peta tetap tampil di kiri.
    tempat_situasi = st.container()
    with st.container(key="baris_peta"):
        kiri, kanan = st.columns([2.15, 1], gap="medium")

    # 2. Form laporan
    with kanan, st.container(key="panel_form"):
        with st.form("form_laporan"):
            st.subheader("Report a hot spot")
            nama = st.text_input("Location name", placeholder="Near the city forest", max_chars=60)
            k1, k2 = st.columns(2)
            lat_baru = k1.number_input("Latitude", min_value=-90.0, max_value=90.0, value=-6.5950, step=0.01, format="%.4f",
                                      help="In Google Maps, press and hold a spot (right-click on a computer) to see its coordinates.")
            lon_baru = k2.number_input("Longitude", min_value=-180.0, max_value=180.0, value=106.8160, step=0.01, format="%.4f")
            suhu_baru = st.slider("Estimated temperature (°C)", 15.0, 55.0, 35.0, 0.5, format="%.1f")
            kelembapan_baru = st.slider("Estimated humidity (%)", 5.0, 100.0, 60.0, 1.0, format="%.0f")
            tempat_pesan = st.container()   # hasil muncul tepat di atas tombol, tempat mata pengguna berada
            kirim = st.form_submit_button("Submit report", type="primary", width="stretch")

        # 3. Simpan laporan baru
        baru_masuk = False
        if kirim:
            if nama.strip() == "":
                tempat_pesan.error("Enter a location name, then submit again.")
            else:
                baris_baru = pd.DataFrame({
                    "Lokasi": [nama.strip()],
                    "lat": [lat_baru],
                    "lon": [lon_baru],
                    "Suhu": [suhu_baru],
                    "Kelembapan": [kelembapan_baru],
                    "Sumber": ["User report"],
                    "Waktu": [datetime.now(WIB).strftime("%H:%M")],
                })
                st.session_state.laporan = pd.concat(
                    [st.session_state.laporan, baris_baru], ignore_index=True
                )
                baru_masuk = True

    # 4. Ambil data terbaru, lalu hitung indeks dan statusnya
    data = st.session_state.laporan.copy()
    data["Indeks"] = [hitung_indeks(s, k) for s, k in zip(data["Suhu"], data["Kelembapan"])]
    data["Status"] = [tentukan_status(i) for i in data["Indeks"]]

    # 5. Isi tempat yang tadi dipesan
    with tempat_situasi:
        ui.situasi(data.loc[data["Indeks"].idxmin()])   # indeks terkecil = paling berbahaya
    with kiri, st.container(key="bingkai_peta"):
        ui.peta(data, baru_masuk)
    if baru_masuk:
        with tempat_pesan:
            ui.laporan_masuk(data)

    # 6. Kenapa risikonya begitu, dan perbandingan suhu
    st.space("small")
    with st.container(key="baris_banding"):
        kolom_risiko, kolom_suhu = st.columns([1.45, 1], gap="large")
    with kolom_risiko:
        st.subheader("Why each place has its risk level")
        st.caption("Heat and dry air together push a place toward EXTREME. Heat alone is not enough.")
        ui.grafik_risiko(data)
    with kolom_suhu:
        st.subheader("Temperature by location")
        st.caption("Estimated or simulated air temperature, hottest first.")
        ui.grafik_suhu(data)

    st.subheader("Monitoring data")
    ui.tabel_laporan(data)


# ---------- TAB 2: KALKULATOR ----------
with tab2:
    # 1. Nilai awal
    if "suhu" not in st.session_state:
        st.session_state.suhu = 35.0
        st.session_state.kelembapan = 35.0
        st.session_state.cuaca = None   # hasil Open-Meteo terakhir

    with st.container(key="baris_hitung"):
        kiri, kanan = st.columns([1, 1.6], gap="large")

    with kiri:
        with st.container(key="panel_input"):
            st.subheader("Weather conditions")

            # 2. Tombol: SIMPAN cuaca ke ingatan
            if st.button("Get current Bogor weather", width="stretch"):
                try:
                    with st.spinner("Asking Open-Meteo..."):
                        cuaca = ambil_cuaca(-6.5971, 106.8060)
                    st.session_state.suhu = float(cuaca["temperature_2m"])
                    st.session_state.kelembapan = float(cuaca["relative_humidity_2m"])
                    st.session_state.cuaca = cuaca
                except requests.RequestException:
                    st.error("Could not get the weather. Check your internet connection, or set the values yourself.")

            # 3. Kontrol: BACA dari ingatan
            suhu = st.slider("Air temperature (°C)", 15.0, 55.0, step=0.1, format="%.1f", key="suhu")
            kelembapan = st.slider("Relative humidity (%)", 5.0, 100.0, step=1.0, format="%.0f", key="kelembapan")

            # 4. Begitu nilainya digeser, datanya bukan lagi data Open-Meteo
            cuaca = st.session_state.cuaca
            masih_asli = (cuaca is not None and suhu == cuaca["temperature_2m"]
                          and kelembapan == cuaca["relative_humidity_2m"])
            ui.asal_nilai(cuaca["time"] if masih_asli else None)

    # 5. Hitung dan tampilkan
    indeks = hitung_indeks(suhu, kelembapan)
    with kiri:
        ui.rincian_hitungan(suhu, kelembapan, indeks)
    with kanan:
        ui.papan_bahaya(indeks, tentukan_status(indeks))


# ---------- TAB 3: PANDUAN DARURAT ----------
with tab3:
    ui.nomor_darurat()
    st.caption("If 112 does not connect, call 113 or your local BPBD.")
    with st.container(key="baris_panduan"):
        kiri, kanan = st.columns([1.45, 1], gap="large")
    with kiri:
        ui.panduan_api()
    with kanan:
        ui.panduan_panas()
