import pandas as pd
import requests
import streamlit as st

from logika import WARNA, hitung_indeks, tentukan_status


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


def tampilkan_saran(status):
    """Tampilkan status beserta apa yang harus dilakukan pengguna."""
    if status == "EXTREME":
        st.error("EXTREME: Do not light any fire. Follow BPBD updates and be ready to leave.")
    elif status == "HIGH":
        st.warning("HIGH: Avoid burning waste or land. Report any smoke you see.")
    elif status == "MODERATE":
        st.info("MODERATE: Be careful with fire and check the weather again later.")
    else:
        st.success("LOW: Fire is unlikely in this weather. Stay careful with fire.")


st.set_page_config(page_title="HeatGuard", page_icon="🔥", layout="wide")

st.title("🔥 HeatGuard")
st.write("Check fire-weather danger, report hot spots, and know what to do.")

tab1, tab2, tab3 = st.tabs(["Map & Reports", "Calculator", "Emergency Guide"])


# ---------- TAB 1: PETA DAN LAPORAN ----------
with tab1:
    # 1. Siapkan data awal, hanya sekali
    if "laporan" not in st.session_state:
        st.session_state.laporan = pd.DataFrame({
            "Lokasi": ["Bogor Tengah", "Ciawi", "Tanah Sareal", "Megamendung"],
            "lat": [-6.5971, -6.7123, -6.5412, -6.6500],
            "lon": [106.8060, 106.8450, 106.7900, 106.9000],
            "Suhu": [38.5, 36.2, 34.8, 39.1],
            "Kelembapan": [40.0, 70.0, 65.0, 30.0],
            "Sumber": ["Simulated"] * 4,
        })

    # Kolom kiri dua kali lebih lebar daripada kolom kanan
    kiri, kanan = st.columns([2, 1])

    # 2. Form ditulis lebih dulu, supaya laporan baru tersimpan sebelum peta digambar
    with kanan:
        st.subheader("Report a hot spot")
        with st.form("form_laporan"):
            nama = st.text_input("Location name", placeholder="Example: near the city forest")
            lat_baru = st.number_input("Latitude", min_value=-90.0, max_value=90.0, value=-6.5950, format="%.4f")
            lon_baru = st.number_input("Longitude", min_value=-180.0, max_value=180.0, value=106.8160, format="%.4f")
            suhu_baru = st.number_input("Temperature at the location (°C)", min_value=15.0, max_value=55.0, value=35.0)
            kelembapan_baru = st.number_input("Humidity at the location (%)", min_value=5.0, max_value=100.0, value=60.0)
            kirim = st.form_submit_button("Submit report", type="primary")

        # 3. Simpan laporan baru
        if kirim:
            if nama.strip() == "":
                st.error("Location name is required.")
            else:
                baris_baru = pd.DataFrame({
                    "Lokasi": [nama.strip()],
                    "lat": [lat_baru],
                    "lon": [lon_baru],
                    "Suhu": [suhu_baru],
                    "Kelembapan": [kelembapan_baru],
                    "Sumber": ["User report"],
                })
                st.session_state.laporan = pd.concat(
                    [st.session_state.laporan, baris_baru], ignore_index=True
                )
                st.success(f"Report for {nama.strip()} added.")

    # 4. Ambil data terbaru, lalu hitung status dan warnanya
    data = st.session_state.laporan.copy()

    daftar_status = []
    daftar_warna = []
    for i in range(len(data)):
        indeks_lokasi = hitung_indeks(data["Suhu"][i], data["Kelembapan"][i])
        status_lokasi = tentukan_status(indeks_lokasi)
        daftar_status.append(status_lokasi)
        daftar_warna.append(WARNA[status_lokasi])

    data["Status"] = daftar_status
    data["Warna"] = daftar_warna

    # 5. Gambar peta di kolom kiri
    with kiri:
        st.subheader("Fire danger map")
        # Kalau semua titik berdekatan, pakai zoom 10. Kalau berjauhan, biarkan Streamlit memilih.
        jarak_lat = data["lat"].max() - data["lat"].min()
        jarak_lon = data["lon"].max() - data["lon"].min()
        zoom = 10 if max(jarak_lat, jarak_lon) < 0.3 else None
        st.map(data, latitude="lat", longitude="lon", color="Warna", size=500, zoom=zoom)
        st.caption("Red = EXTREME, orange = HIGH, blue = MODERATE, green = LOW. "
                   "The four starting locations use simulated data.")

    # 6. Tabel dan grafik
    st.subheader("All reports")
    st.dataframe(
        data[["Lokasi", "Suhu", "Kelembapan", "Status", "Sumber"]].rename(columns={
            "Lokasi": "Location",
            "Suhu": "Temperature (°C)",
            "Kelembapan": "Humidity (%)",
            "Status": "Risk level",
            "Sumber": "Source",
        }),
        hide_index=True,
    )

    st.subheader("Temperature by location")
    st.bar_chart(data, x="Lokasi", y="Suhu", x_label="Location", y_label="Temperature (°C)")


# ---------- TAB 2: KALKULATOR ----------
with tab2:
    st.subheader("Fire danger calculator")

    # 1. Nilai awal
    if "suhu" not in st.session_state:
        st.session_state.suhu = 35.0
        st.session_state.kelembapan = 35.0

    # 2. Tombol: SIMPAN cuaca ke ingatan
    if st.button("Get current Bogor weather"):
        try:
            cuaca = ambil_cuaca(-6.5971, 106.8060)
            st.session_state.suhu = float(cuaca["temperature_2m"])
            st.session_state.kelembapan = float(cuaca["relative_humidity_2m"])
            st.success(f"Open-Meteo weather model data, {cuaca['time']} WIB")
        except requests.RequestException:
            st.error("Could not get the weather. Check your internet or enter the values yourself.")

    # 3. Kotak input: BACA dari ingatan
    suhu = st.number_input("Air temperature (°C)", min_value=15.0, max_value=55.0, key="suhu")
    kelembapan = st.number_input("Humidity (%)", min_value=5.0, max_value=100.0, key="kelembapan")

    # 4. Hitung dan tampilkan
    indeks = hitung_indeks(suhu, kelembapan)
    st.metric("Ångström index", f"{indeks:.2f}")
    st.caption("Lower index = higher fire danger. Wind is not included.")
    tampilkan_saran(tentukan_status(indeks))


# ---------- TAB 3: PANDUAN DARURAT ----------
with tab3:
    st.subheader("During extreme heat")
    st.markdown("""
- Drink water regularly. Do not wait until you feel thirsty.
- Avoid heavy outdoor activity between 11:00 and 15:00.
- Confusion, fainting, or a very hot body are warning signs. Get medical help and cool the person down.
""")

    st.subheader("During a fire or heavy smoke")
    st.markdown("""
- Move away from the fire and follow evacuation orders from BPBD (the local disaster agency).
- If there is only smoke and no evacuation order, stay indoors and close the windows.
- Wear a well-fitted N95 mask. A wet cloth does not filter fine smoke particles well.
""")
