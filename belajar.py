"""Halaman belajar: lihat isi kode bergerak. Jalankan: streamlit run belajar.py"""
import streamlit as st

from logika import hitung_indeks, tentukan_status

st.set_page_config(page_title="Belajar HeatGuard", page_icon="📘")
st.title("📘 Lihat kodenya bekerja")
st.write("Tebak dulu hasilnya, baru geser atau klik.")

t1, t2, t3, t4 = st.tabs(["1. Fungsi", "2. if / elif", "3. for", "4. session_state"])

# ---------- 1. FUNGSI ----------
with t1:
    st.write("Fungsi menerima bahan, menghitung, lalu mengirim hasil dengan `return`.")
    s = st.slider("suhu", 15, 45, 35)
    k = st.slider("kelembapan", 5, 100, 35)
    st.code(f"""hitung_indeks({s}, {k})

kelembapan / 20    = {k} / 20        = {k / 20:.2f}
(27 - suhu) / 10   = (27 - {s}) / 10 = {(27 - s) / 10:.2f}
return               {k / 20:.2f} + ({(27 - s) / 10:.2f}) = {hitung_indeks(s, k):.2f}""", language="text")
    st.info("Coba: naikkan suhu saja. Indeksnya naik atau turun? Kenapa?")

# ---------- 2. IF / ELIF ----------
with t2:
    st.write("Python mengecek dari atas dan berhenti di syarat pertama yang benar.")
    x = st.slider("indeks", 0.0, 6.0, 2.5, 0.1)
    cabang = [
        ("if indeks <= 2:", x <= 2, "EXTREME"),
        ("elif indeks <= 2.5:", x <= 2.5, "HIGH"),
        ("elif indeks <= 4:", x <= 4, "MODERATE"),
        ("else:", True, "LOW"),
    ]
    ketemu = False
    for syarat, benar, hasil in cabang:
        if ketemu:
            st.write(f"⚪ `{syarat}` tidak dicek lagi")
        elif benar:
            st.write(f"✅ `{syarat}` benar, `return \"{hasil}\"`")
            ketemu = True
        else:
            st.write(f"❌ `{syarat}` salah, lanjut ke bawah")
    st.info("Coba: 2.5 lalu 2.6. Apa yang berubah, dan tanda mana penyebabnya?")

# ---------- 3. FOR ----------
with t3:
    lokasi = ["Bogor Tengah", "Ciawi", "Tanah Sareal", "Megamendung"]
    suhu = [38.5, 36.2, 34.8, 39.1]
    kelembapan = [40, 70, 65, 30]
    st.code("""daftar_status = []
for i in range(len(suhu)):
    indeks = hitung_indeks(suhu[i], kelembapan[i])
    daftar_status.append(tentukan_status(indeks))""")
    putaran = st.slider("Sudah berapa putaran?", 0, 4, 0)
    daftar_status = []
    for i in range(putaran):
        indeks = hitung_indeks(suhu[i], kelembapan[i])
        daftar_status.append(tentukan_status(indeks))
        st.write(f"`i = {i}` → {lokasi[i]}: indeks {indeks:.2f} → `append(\"{daftar_status[i]}\")`")
    st.write("Isi `daftar_status` sekarang:")
    st.code(str(daftar_status))
    st.info("Coba: sebelum menggeser ke 3, tebak status Tanah Sareal.")

# ---------- 4. SESSION STATE ----------
with t4:
    st.write("Setiap klik membuat Streamlit menjalankan ulang seluruh file dari atas.")
    biasa = 0
    if "ingat" not in st.session_state:
        st.session_state.ingat = 0
    if st.button("Tambah 1"):
        biasa = biasa + 1
        st.session_state.ingat = st.session_state.ingat + 1
    a, b = st.columns(2)
    a.metric("Variabel biasa", biasa)
    b.metric("st.session_state", st.session_state.ingat)
    st.info("Klik beberapa kali. Kenapa yang kiri tidak pernah lebih dari 1? "
            "Lalu tekan F5 dan lihat yang kanan.")
