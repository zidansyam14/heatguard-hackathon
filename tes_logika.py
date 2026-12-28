"""Jalankan: python tes_logika.py"""
from logika import WARNA, hitung_indeks, tentukan_status

# Hitungan yang sudah dicek di kertas
assert round(hitung_indeks(35, 35), 2) == 0.95
assert round(hitung_indeks(27, 100), 2) == 5.00
assert round(hitung_indeks(32, 60), 2) == 2.50

# Angka tepat di batas adalah tempat bug paling sering muncul
assert tentukan_status(2) == "EXTREME"
assert tentukan_status(2.01) == "HIGH"
assert tentukan_status(2.5) == "HIGH"
assert tentukan_status(2.51) == "MODERATE"
assert tentukan_status(4) == "MODERATE"
assert tentukan_status(4.01) == "LOW"

# Setiap status harus punya warna
for status in ["EXTREME", "HIGH", "MODERATE", "LOW"]:
    assert status in WARNA

print("Semua tes lolos.")
