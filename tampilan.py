"""Wajah HeatGuard: warna, HTML, peta, dan grafik. Tidak ada rumus bahaya di sini.

Rumusnya ada di logika.py. File ini memakainya hanya untuk menggambar batas kelas di grafik.

Aturan warna: hijau, kuning, oranye, dan merah hanya untuk tingkat bahaya.
Tombol, tab, slider, dan batang suhu memakai warna netral.
"""
import base64
import html
import math
from pathlib import Path

import altair as alt
import pandas as pd
import pydeck as pdk
import streamlit as st

from logika import hitung_indeks, tentukan_status

FOLDER = Path(__file__).parent / "assets"

# Urutan dari paling berbahaya. Yang menentukan status adalah tentukan_status() di logika.py.
KELAS = {
    "EXTREME": {"warna": "#DB3B2B"},
    "HIGH": {"warna": "#F07428"},
    "MODERATE": {"warna": "#EBCB5E"},
    "LOW": {"warna": "#83B07E"},
}

SARAN = {
    "EXTREME": ["Do not light any fire.", "Follow BPBD updates and be ready to leave."],
    "HIGH": ["Avoid burning waste or land.", "Report any smoke you see."],
    "MODERATE": ["Be careful with fire.", "Check the weather again later."],
    "LOW": ["Fire is unlikely in this weather.", "Stay careful with fire."],
}


def _gambar(isi):
    """Pasang HTML yang berisi <svg>. st.html() membuang SVG, jadi dipakai st.markdown().

    Spasi di awal baris dihapus, karena Markdown menganggapnya sebagai blok kode.
    Jangan memasukkan teks dari pengguna ke sini.
    """
    st.markdown("".join(baris.strip() + " " for baris in isi.splitlines()), unsafe_allow_html=True)


def _pendek(nama):
    return nama if len(nama) <= 24 else nama[:23] + "…"


def _sumber(teks):
    return "Citizen report" if teks == "User report" else teks


def pasang_gaya():
    """Muat gaya.css dan pola kontur ke halaman."""
    kontur = base64.b64encode((FOLDER / "kontur.svg").read_bytes()).decode()
    css = (FOLDER / "gaya.css").read_text(encoding="utf-8")
    st.html(f"<style>:root{{--kontur:url('data:image/svg+xml;base64,{kontur}')}}\n{css}</style>")


def kepala():
    _gambar("""
<header class="hg hg-brand">
  <svg viewBox="0 0 60 34" aria-hidden="true">
    <path d="M3 31A27 27 0 0 1 11 12" stroke="#83B07E" stroke-width="6" fill="none"/>
    <path d="M13.500 9.500A27 27 0 0 1 29 4" stroke="#EBCB5E" stroke-width="6" fill="none"/>
    <path d="M32 4A27 27 0 0 1 47 9.500" stroke="#F07428" stroke-width="6" fill="none"/>
    <path d="M49.500 12A27 27 0 0 1 57 31" stroke="#DB3B2B" stroke-width="6" fill="none"/>
    <path d="M27 31L46 16L32.500 33Z" fill="#E9E0CB"/>
  </svg>
  <b>HeatGuard</b><span>Extreme heat and wildfire early warning</span>
</header>""")


# ---------- TAB 1 ----------
def situasi(teratas):
    """Satu kalimat besar: titik mana yang paling berbahaya."""
    status = teratas["Status"]
    asal = "Simulated reading" if teratas["Sumber"] == "Simulated" else "Citizen report"
    # Cahaya di sudut kanan atas halaman memakai warna bahaya tertinggi saat ini
    st.html(f"<style>:root{{--tingkat:{KELAS[status]['warna']}}}</style>")
    st.html(f"""
<section class="hg hg-now" id="hotspot-map">
  <div>
    <h2>{html.escape(teratas["Lokasi"])} has the highest fire danger</h2>
    <p><span class="hg-tag"><i class="hg-dot" style="--c:{KELAS[status]["warna"]}"></i>{status}</span>
    &nbsp; {asal}, {teratas["Waktu"]} WIB</p>
  </div>
  <dl class="hg-now-read">
    <div><dt>Danger index</dt><dd>{teratas["Indeks"]:.2f}</dd></div>
    <div><dt>Temperature</dt><dd>{teratas["Suhu"]:.1f} °C</dd></div>
    <div><dt>Humidity</dt><dd>{teratas["Kelembapan"]:.0f}%</dd></div>
  </dl>
</section>""")


def _rgb(kode):
    return [int(kode[i:i + 2], 16) for i in (1, 3, 5)]


def peta(data, baru_masuk=False):
    """Peta titik bahaya. Garis lintang/bujur ikut digambar, jadi tetap terbaca saat internet mati.

    baru_masuk=True menandai baris terakhir sebagai laporan yang baru saja dikirim.
    """
    terakhir = len(data) - 1 if baru_masuk else None
    titik = pd.DataFrame({
        "lat": data["lat"],
        "lon": data["lon"],
        "nama": [("New: " if i == terakhir else "") + _pendek(n) for i, n in enumerate(data["Lokasi"])],
        "aman": data["Lokasi"].map(html.escape),
        "status": data["Status"],
        "rincian": [f"Index {i:.2f}, {s:.1f} °C, {k:.0f}% humidity"
                    for i, s, k in zip(data["Indeks"], data["Suhu"], data["Kelembapan"])],
        "asal": data["Sumber"].map(_sumber) + ", " + data["Waktu"] + " WIB",
        "warna": [_rgb(KELAS[s]["warna"]) for s in data["Status"]],
        "cahaya": [_rgb(KELAS[s]["warna"]) + [46] for s in data["Status"]],
        "besar": [{"EXTREME": 40, "HIGH": 32, "MODERATE": 25, "LOW": 20}[s] for s in data["Status"]],
        # Label laporan warga di bawah titik, supaya tidak menimpa label data simulasi
        "geser": [[0, -27] if s == "Simulated" else [0, 27] for s in data["Sumber"]],
        "tepi": [[15, 26, 22] if s == "Simulated" else [233, 224, 203] for s in data["Sumber"]],
    })

    # Pilih zoom supaya semua titik masuk layar
    tengah_lat = (data["lat"].min() + data["lat"].max()) / 2
    tengah_lon = (data["lon"].min() + data["lon"].max()) / 2
    lebar = max(data["lat"].max() - data["lat"].min(), data["lon"].max() - data["lon"].min(), 0.05)
    zoom = min(max(math.log2(225 / lebar), 0.5), 11)

    # Garis kisi: jaraknya mengikuti lebar area
    jarak = next((j for j in (0.05, 0.1, 0.25, 0.5, 1, 2, 5, 10, 20) if j >= lebar / 4), 30)
    garis = []
    awal_lat, awal_lon = round(tengah_lat / jarak), round(tengah_lon / jarak)
    for n in range(-12, 13):
        la, lo = (awal_lat + n) * jarak, (awal_lon + n) * jarak
        if abs(la) <= 85:
            garis.append({"a": [(awal_lon - 12) * jarak, la], "b": [(awal_lon + 12) * jarak, la]})
        garis.append({"a": [lo, max(-85, (awal_lat - 12) * jarak)], "b": [lo, min(85, (awal_lat + 12) * jarak)]})

    lapisan = [
        pdk.Layer("LineLayer", garis, get_source_position="a", get_target_position="b",
                  get_color=[233, 224, 203, 26], get_width=1),
        pdk.Layer("ScatterplotLayer", titik, get_position="[lon, lat]", get_fill_color="cahaya",
                  get_radius="besar", radius_units=pdk.types.String("pixels")),
        pdk.Layer("ScatterplotLayer", titik, get_position="[lon, lat]", get_fill_color="warna",
                  get_line_color="tepi", stroked=True, line_width_min_pixels=2.5,
                  get_radius=9, radius_units=pdk.types.String("pixels"), pickable=True),
        pdk.Layer("TextLayer", titik, get_position="[lon, lat]", get_text="nama", get_size=14,
                  get_color=[23, 35, 29], get_pixel_offset="geser",
                  background=True, get_background_color=[233, 224, 203], background_padding=[7, 4],
                  font_family=pdk.types.String("Atkinson Hyperlegible Next, sans-serif"),
                  font_weight=600, character_set=pdk.types.String("auto")),
    ]
    if baru_masuk:   # lingkaran besar di sekitar laporan yang baru masuk
        lapisan.insert(3, pdk.Layer(
            "ScatterplotLayer", titik.tail(1), get_position="[lon, lat]", filled=False, stroked=True,
            get_line_color=[233, 224, 203], line_width_min_pixels=2,
            get_radius=17, radius_units=pdk.types.String("pixels")))
    st.pydeck_chart(pdk.Deck(
        layers=lapisan,
        initial_view_state=pdk.ViewState(latitude=tengah_lat, longitude=tengah_lon, zoom=zoom),
        map_provider="carto", map_style="dark",
        tooltip={
            "html": "<b>{aman}</b><br>{status}<br>{rincian}<br>{asal}",
            "style": {"backgroundColor": "#E9E0CB", "color": "#17231D", "borderRadius": "4px",
                      "fontSize": "14px", "lineHeight": "1.5"},
        },
    ), height=480)

    isi = "".join(f'<span><i class="hg-dot" style="--c:{k["warna"]}"></i>{nama}</span>'
                  for nama, k in KELAS.items())
    simulasi = int((data["Sumber"] == "Simulated").sum())
    warga = len(data) - simulasi
    st.html(f"""<div class="hg hg-legend">{isi}<span><i class="hg-dot ring"></i>Citizen report</span>
    <p>{simulasi} simulated, {warga} from citizens</p></div>""")


def laporan_masuk(data):
    """Konfirmasi setelah kirim: nama, status, dan posisinya dibanding lokasi lain."""
    baru = data.iloc[-1]
    peringkat = int((data["Indeks"] < baru["Indeks"]).sum()) + 1
    st.html(f"""
<div class="hg hg-sent" role="status">
  <p><strong>{html.escape(baru["Lokasi"])}</strong> is on the map.</p>
  <p><span class="hg-tag"><i class="hg-dot" style="--c:{KELAS[baru["Status"]]["warna"]}"></i>{baru["Status"]}</span>,
  number {peringkat} of {len(data)} by danger.</p>
  <a href="#hotspot-map">See it on the map</a>
</div>""")


@st.cache_data
def _wilayah_kelas(suhu_min, suhu_maks):
    """Di suhu tertentu, dari kelembapan berapa sampai berapa tiap kelas berlaku?

    Jawabannya ditanyakan ke logika.py, bukan ditulis ulang di sini. Kalau rumus
    atau batasnya diubah di sana, gambar ini ikut berubah.
    """
    baris = []
    for n in range(21):
        suhu = suhu_min + n * (suhu_maks - suhu_min) / 20
        kelas = [tentukan_status(hitung_indeks(suhu, h / 10)) for h in range(1001)]
        bawah = 0.0
        for nama in KELAS:   # udara makin lembap: EXTREME, HIGH, MODERATE, LOW
            atas = bawah + kelas.count(nama) / 10
            baris.append({"Suhu": suhu, "Bawah": bawah, "Atas": min(atas, 100), "Status": nama})
            bawah = atas
    return pd.DataFrame(baris)


def _pilih_label(data):
    """Beri nama pada titik, mulai dari yang paling berbahaya. Lewati yang akan bertumpuk."""
    dipakai, label = [], {}
    for i, b in data.sort_values("Indeks").iterrows():
        bebas = all(abs(b["Kelembapan"] - h) > 4.5 or abs(b["Suhu"] - s) > 5 for s, h in dipakai)
        if bebas:
            dipakai.append((b["Suhu"], b["Kelembapan"]))
        label[i] = _pendek(b["Lokasi"]) if bebas else ""
    return [label[i] for i in data.index]


def grafik_risiko(data):
    """Suhu lawan kelembapan. Warna latar adalah kelas bahaya di kombinasi itu."""
    suhu_min, suhu_maks = min(28.0, data["Suhu"].min() - 2), max(44.0, data["Suhu"].max() + 3)
    wilayah = _wilayah_kelas(suhu_min, suhu_maks)
    skala = alt.Scale(domain=list(KELAS), range=[k["warna"] for k in KELAS.values()])
    sumbu = {"labelFontSize": 14, "titleFontSize": 14, "titleFontWeight": "normal",
             "grid": False, "domain": False, "ticks": False}
    x = alt.X("Suhu:Q", title="Temperature (°C)", axis=alt.Axis(tickMinStep=5, **sumbu),
              scale=alt.Scale(domain=[suhu_min, suhu_maks], nice=False, zero=False))
    y = {"title": "Humidity (%)", "scale": alt.Scale(domain=[0, 100]),
         "axis": alt.Axis(values=[0, 20, 40, 60, 80, 100], **sumbu)}

    latar = alt.Chart(wilayah).mark_area(opacity=0.3).encode(
        x=x, y=alt.Y("Bawah:Q", **y), y2="Atas:Q", color=alt.Color("Status:N", scale=skala, legend=None))
    batas = alt.Chart(wilayah[wilayah["Bawah"] > 0]).mark_line(color="#0F1A16", strokeWidth=2, clip=True).encode(
        x=x, y=alt.Y("Bawah:Q", **y), detail="Status:N")

    kiri = wilayah[wilayah["Suhu"] == suhu_min].copy()
    kiri["Tengah"] = (kiri["Bawah"] + kiri["Atas"]) / 2
    nama_kelas = alt.Chart(kiri).mark_text(align="left", dx=12, fontSize=14, fontWeight=700, color="#E9E0CB").encode(
        x=x, y=alt.Y("Tengah:Q", **y), text="Status:N")

    titik = data[["Lokasi", "Suhu", "Kelembapan", "Indeks", "Status", "Sumber"]].copy()
    titik["Label"] = _pilih_label(titik)
    titik["Tepi"] = ["#0F1A16" if s == "Simulated" else "#E9E0CB" for s in titik["Sumber"]]
    dasar = alt.Chart(titik).encode(x=x, y=alt.Y("Kelembapan:Q", **y))
    bulat = dasar.mark_circle(size=230, opacity=1, strokeWidth=2.5).encode(
        color=alt.Color("Status:N", scale=skala, legend=None),
        stroke=alt.Stroke("Tepi:N", scale=None),
        tooltip=[alt.Tooltip("Lokasi:N", title="Location"), alt.Tooltip("Status:N", title="Risk level"),
                 alt.Tooltip("Indeks:Q", title="Danger index", format=".2f"),
                 alt.Tooltip("Suhu:Q", title="Temperature (°C)", format=".1f"),
                 alt.Tooltip("Kelembapan:Q", title="Humidity (%)", format=".0f")])
    # Titik di sisi kanan diberi nama di sebelah kirinya, supaya nama tidak terpotong tepi grafik
    huruf = {"fontSize": 14, "fontWeight": 600, "color": "#E9E0CB"}
    tengah = suhu_min + 0.6 * (suhu_maks - suhu_min)
    nama_kanan = dasar.transform_filter(alt.datum.Suhu <= tengah).mark_text(align="left", dx=14, **huruf).encode(text="Label:N")
    nama_kiri = dasar.transform_filter(alt.datum.Suhu > tengah).mark_text(align="right", dx=-14, **huruf).encode(text="Label:N")
    st.altair_chart((latar + batas + nama_kelas + bulat + nama_kanan + nama_kiri).properties(height=380))


def grafik_suhu(data):
    """Batang mendatar: suhu tiap lokasi, dari yang terpanas."""
    tabel = data[["Lokasi", "Suhu"]].copy()
    # Nama kembar diberi nomor, supaya batangnya tidak ditumpuk jadi satu
    urutan = tabel.groupby("Lokasi").cumcount()
    tabel["Nama"] = [n if u == 0 else f"{n} ({u + 1})" for n, u in zip(tabel["Lokasi"], urutan)]
    tabel = tabel.nlargest(12, "Suhu")

    dasar = alt.Chart(tabel).encode(
        y=alt.Y("Nama:N", sort=None, title=None,
                axis=alt.Axis(labelLimit=150, labelFontSize=14, ticks=False, domain=False, labelPadding=10)),
        x=alt.X("Suhu:Q", title="Temperature (°C)", scale=alt.Scale(domain=[0, 60]),
                axis=alt.Axis(values=[0, 20, 40, 60], labelFontSize=14, titleFontSize=14, titleFontWeight="normal",
                              gridColor="#24362E", domain=False, ticks=False)),
        tooltip=[alt.Tooltip("Lokasi:N", title="Location"),
                 alt.Tooltip("Suhu:Q", title="Temperature (°C)", format=".1f")],
    )
    # Satu warna netral: grafik ini tentang suhu, bukan tentang kelas bahaya
    batang = dasar.mark_bar(size=22, cornerRadiusEnd=4, color="#A9B7AB")
    angka = dasar.mark_text(align="left", dx=8, fontSize=14, font="Atkinson Hyperlegible Mono",
                            color="#E9E0CB").encode(text=alt.Text("Suhu:Q", format=".1f"))
    st.altair_chart((batang + angka).properties(height=max(380, 70 + 40 * len(tabel))))


def tabel_laporan(data):
    tabel = data.iloc[::-1][["Lokasi", "Status", "Indeks", "Suhu", "Kelembapan", "Waktu", "Sumber", "lat", "lon"]]
    tabel["Sumber"] = tabel["Sumber"].map(_sumber)
    tabel = tabel.rename(columns={
        "Waktu": "Timestamp", "Lokasi": "Location", "Suhu": "Temperature (°C)",
        "Kelembapan": "Humidity (%)", "Indeks": "Danger index", "Status": "Risk level",
        "lat": "Latitude", "lon": "Longitude", "Sumber": "Source",
    })
    gaya = tabel.style.map(
        lambda s: f"background-color: {KELAS[s]['warna']}; color: {'#FFFFFF' if s == 'EXTREME' else '#17231D'}; font-weight: 700",
        subset=["Risk level"],
    )
    st.dataframe(gaya, hide_index=True, column_config={
        "Location": st.column_config.TextColumn(pinned=True),
        "Temperature (°C)": st.column_config.NumberColumn(format="%.1f"),
        "Humidity (%)": st.column_config.NumberColumn(format="%.0f"),
        "Danger index": st.column_config.NumberColumn(format="%.2f", help="Lower index means higher fire danger."),
        "Latitude": st.column_config.NumberColumn(format="%.4f"),
        "Longitude": st.column_config.NumberColumn(format="%.4f"),
    })


# ---------- TAB 2 ----------
def sudut_jarum(indeks):
    """Ubah indeks menjadi sudut jarum: -90 (kiri, LOW) sampai 90 (kanan, EXTREME).

    Tiap kelas mendapat 45 derajat, seperti papan bahaya kebakaran di taman nasional.
    """
    batas = [6.2, 4.0, 2.5, 2.0, -2.6]   # ujung skala mengikuti rentang input
    indeks = min(max(indeks, batas[-1]), batas[0])
    for n in range(4):
        atas, bawah = batas[n], batas[n + 1]
        if indeks >= bawah:
            return -90 + 45 * n + 45 * (atas - indeks) / (atas - bawah)


def _titik(r, derajat):
    """Koordinat di papan. 0 derajat = tegak lurus ke atas."""
    a = math.radians(derajat)
    return f"{300 + r * math.sin(a):.1f} {290 - r * math.cos(a):.1f}"


def papan_bahaya(indeks, status):
    gambar = ""
    for n, nama in enumerate(reversed(KELAS)):
        a, b = -90 + 45 * n + 0.6, -45 + 45 * n - 0.6
        redup = 1 if nama == status else 0.42
        gambar += (f'<path d="M{_titik(262, a)}A262 262 0 0 1 {_titik(262, b)}L{_titik(128, b)}'
                   f'A128 128 0 0 0 {_titik(128, a)}Z" fill="{KELAS[nama]["warna"]}" opacity="{redup}"/>')
        tengah = -67.5 + 45 * n
        x, y = _titik(205, tengah).split()
        warna = "#FFFFFF" if nama == status == "EXTREME" else "#17231D"
        gambar += (f'<text x="{x}" y="{y}" transform="rotate({tengah} {x} {y})" text-anchor="middle" '
                   f'font-size="21" fill="{warna}">{nama}</text>')
    for derajat, teks in ((-45, "4.0"), (0, "2.5"), (45, "2.0")):
        x, y = _titik(277, derajat).split()
        gambar += (f'<text class="tick" x="{x}" y="{y}" text-anchor="middle" font-size="16" '
                   f'fill="#17231D">{teks}</text>')

    saran = "".join(f"<li>{s}</li>" for s in SARAN[status])
    _gambar(f"""
<section class="hg hg-sign">
  <svg viewBox="0 -14 600 326" role="img" aria-label="Fire danger dial pointing at {status}, index {indeks:.2f}">
    {gambar}
    <g class="hg-needle" style="--sudut:{sudut_jarum(indeks):.1f}deg">
      <path d="M291 290L300 108L309 290Z" fill="#17231D"/>
    </g>
    <circle cx="300" cy="290" r="19" fill="#17231D"/><circle cx="300" cy="290" r="6" fill="#E9E0CB"/>
  </svg>
  <div class="hg-verdict">
    <p class="score">{indeks:.2f}<small>Ångström index</small></p>
    <div><h3><i class="hg-dot" style="--c:{KELAS[status]["warna"]}"></i> {status}</h3><ul>{saran}</ul></div>
  </div>
</section>""")


def rincian_hitungan(suhu, kelembapan, indeks):
    st.html(f"""
<div class="hg hg-sum">
  <p class="num">{kelembapan:.1f} / 20 + (27 − {suhu:.1f}) / 10 = {indeks:.2f}</p>
  <p>That is humidity / 20 + (27 − temperature) / 10. A lower index means higher danger.
  Wind is not included. The index was designed for readings taken at 13:00.</p>
</div>""")


def asal_nilai(waktu):
    """Jujur soal data: nilai dari model cuaca, atau diatur sendiri oleh pengguna."""
    if waktu:
        isi = f"<strong>Open-Meteo weather model</strong>, Bogor, {html.escape(waktu.replace('T', ' '))} WIB"
        titik = '<i class="hg-dot" style="--c:var(--sand)"></i>'
    else:
        isi = "<strong>Manual values.</strong> Not live weather."
        titik = '<i class="hg-dot ring"></i>'
    st.html(f'<p class="hg hg-source">{titik}<span>{isi}</span></p>')


# ---------- TAB 3 ----------
def nomor_darurat():
    st.html("""
<nav class="hg hg-call" aria-label="Emergency numbers">
  <a href="tel:112"><b>112</b><span>Any emergency</span></a>
  <a href="tel:113"><b>113</b><span>Fire department</span></a>
  <a href="tel:119"><b>119</b><span>Ambulance</span></a>
  <a href="tel:117"><b>117</b><span>BNPB, disasters</span></a>
</nav>""")


def panduan_api():
    _gambar("""
<article class="hg hg-fire">
  <h2>Wildfire or land fire</h2>
  <ol>
    <li><span class="num">1</span><div><h3>Protect your breathing</h3>
      <p>Wear a well-fitted N95 mask. A wet cloth does not filter fine smoke particles well.</p></div></li>
    <li><span class="num">2</span><div><h3>Get out of the path of the smoke</h3>
      <p>Check which way the wind blows. Move away from the fire, and not in the direction the smoke is going.</p>
      <svg viewBox="0 0 520 170" role="img" aria-label="Wind carries smoke to the right of the fire. Leave sideways, out of the smoke.">
        <path d="M150 88C230 50 330 28 500 14V160C330 148 230 124 150 88Z" fill="#8C8670" opacity=".38"/>
        <path d="M170 88C250 68 340 56 500 48V126C340 118 250 108 170 88Z" fill="#6F6A57" opacity=".38"/>
        <g stroke="#4A574E" stroke-width="2.500" fill="none" stroke-linecap="round"><path d="M14 74H96M86 66L96 74L86 82M14 102H96M86 94L96 102L86 110"/></g>
        <path d="M146 116C122 112 118 88 134 74C136 82 141 83 143 78C146 68 142 60 150 48C152 64 174 74 172 96C171 108 160 118 146 116Z" fill="#DB3B2B"/>
        <g stroke="#17231D" stroke-width="4" fill="none" stroke-linecap="round"><path d="M250 80V20M240 31L250 20L260 31M250 96V152M240 141L250 152L260 141"/></g>
        <g font-size="16" fill="#17231D" font-family="Atkinson Hyperlegible Next, sans-serif"><text x="14" y="56">Wind</text><text x="272" y="24" font-weight="700">Leave sideways</text><text x="492" y="93" text-anchor="end">Smoke path</text></g>
      </svg></div></li>
    <li><span class="num">3</span><div><h3>Go to a safe assembly point</h3>
      <p>Follow evacuation orders from BPBD, the local disaster agency.</p></div></li>
    <li><span class="num">4</span><div><h3>Call for help</h3>
      <p>Call 112 or 113, or your local BPBD. Say where the fire is and which way it is moving.</p></div></li>
  </ol>
  <p class="hg-aside"><strong>Only smoke, and no evacuation order?</strong> Stay indoors and close the windows.</p>
</article>""")


def panduan_panas():
    jam = ""
    for j in range(24):
        kelas = "peak" if 11 <= j < 15 else ""
        jam += f'<i class="{kelas}"></i>'
    st.html(f"""
<article class="hg hg-heat">
  <h2>Extreme heat</h2>
  <section><h3>Stay out of the midday heat</h3>
    <p>Avoid heavy outdoor activity between 11:00 and 15:00.</p>
    <div class="hg-day" aria-hidden="true">{jam}</div>
    <div class="hg-hours" aria-hidden="true"><span style="left:0">00</span><span class="on" style="left:45.8%">11</span><span class="on" style="left:62.5%">15</span><span style="left:100%">24</span></div>
  </section>
  <section><h3>Drink water regularly</h3><p>Do not wait until you feel thirsty.</p></section>
  <section><h3>Know the signs of heat stroke</h3>
    <ul class="signs"><li>Confusion</li><li>Fainting</li><li>Very hot body</li><li>Dizziness or nausea</li></ul>
    <p style="margin-top:.8rem">Heat stroke is an emergency. Call 119 and cool the person down while you wait.</p></section>
</article>""")
