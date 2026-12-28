"""Otak HeatGuard: hanya hitungan, tanpa tampilan. Karena itu mudah dites."""


def hitung_indeks(suhu, kelembapan):
    """Indeks Ångström. Angka KECIL berarti bahaya kebakaran LEBIH TINGGI."""
    return kelembapan / 20 + (27 - suhu) / 10


def tentukan_status(indeks):
    """Ubah angka indeks menjadi salah satu dari empat status."""
    if indeks <= 2:
        return "EXTREME"
    elif indeks <= 2.5:
        return "HIGH"
    elif indeks <= 4:
        return "MODERATE"
    else:
        return "LOW"


# Dictionary: cari warna titik peta berdasarkan status.
WARNA = {
    "EXTREME": "#D32F2F",   # merah
    "HIGH": "#F57C00",      # oranye
    "MODERATE": "#1976D2",  # biru
    "LOW": "#388E3C",       # hijau
}
