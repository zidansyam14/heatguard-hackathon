# Belajar dari HeatGuard

Kode ini ditulis oleh AI. Memilikinya belum berarti kamu bisa membuatnya.
Tujuan panduan ini: kamu bisa menulis ulang dan menjelaskannya sendiri.

## Mulai dengan melihat kodenya bergerak

```powershell
.venv\Scripts\python -m streamlit run belajar.py
```

Ada empat tab: fungsi, if/elif, for, dan session_state. **Tebak dulu, baru geser.**

## Dari layar ke kode

| Yang kamu lihat | Kode yang membuatnya | File |
| --- | --- | --- |
| Tiga tab | `st.tabs([...])` | `app.py` |
| Peta di kiri, form di kanan | `st.columns([2.15, 1])` | `app.py` |
| Warna titik | `KELAS[status]["warna"]` | `tampilan.py` |
| Angka indeks | `hitung_indeks(...)` | `logika.py` |
| Kata EXTREME, HIGH, dan lainnya | `tentukan_status(...)` | `logika.py` |
| Papan jarum dan sarannya | `papan_bahaya(...)` dan `SARAN` | `tampilan.py` |
| Cuaca Bogor | `ambil_cuaca(...)` | `app.py` |
| Grafik batang | `grafik_suhu(...)`, memakai `st.altair_chart` | `tampilan.py` |
| Grafik berwarna suhu dan kelembapan | `grafik_risiko(...)` | `tampilan.py` |

## Yang baru dibanding kodemu

- **`logika.py` dipisah dari `app.py`.** Hitungan bisa dites tanpa membuka aplikasi, dan bisa dipakai juga oleh `belajar.py`.
- **`from logika import hitung_indeks`** mengambil fungsi dari file lain.
- **`st.columns`** membagi layar. Kode form ditulis sebelum peta, tapi peta tetap tampil di kiri.
- **`KELAS`** adalah dictionary berisi dictionary. `KELAS["HIGH"]["warna"]` menghasilkan kode warna oranye.
- **`assert`** di `tes_logika.py` berarti "ini harus benar". Kalau salah, program berhenti.
- **`indeks < 2` menjadi `indeks <= 2`.** Sumber yang dipakai di README memasukkan angka 2 tepat ke kelas paling berbahaya.

## Latihan 5 hari

Buat folder baru bernama `latihan`, dan jangan menyentuh kode asli.

1. **Baca dan ubah.** Ganti satu teks, satu warna, dan satu angka di `app.py`. Tebak akibatnya sebelum menyimpan.
2. **Tulis ulang `logika.py`** tanpa melihat. Salin `tes_logika.py` ke folder latihan dan jalankan sampai lolos.
3. **Rusak dengan sengaja.** Ubah `<=` menjadi `<`, hapus satu `key=`, dan pindahkan peta ke atas form di dalam kode. Catat apa yang rusak dan kenapa.
4. **Tulis ulang Tab 2** dari file kosong. Boleh membuka dokumentasi, tidak boleh membuka `app.py`.
5. **Tambahkan fitur sendiri**, misalnya memilih kota untuk data cuacanya.

## Uji dirimu

Jawab keras-keras tanpa melihat kode, seolah juri yang bertanya.

1. Kenapa indeks yang kecil lebih berbahaya?
2. Apa isi `daftar_status` setelah putaran `i = 1`?
3. Kenapa laporan harus disimpan sebelum peta digambar?
4. Kenapa `key="suhu"` harus sama dengan `st.session_state.suhu`?
5. Apa yang terjadi kalau internet mati saat tombol cuaca diklik?
6. Kenapa laporan hilang setelah F5, dan bagaimana memperbaikinya?
7. Apa kelemahan indeks ini untuk Indonesia?

Kalau ada yang belum bisa dijawab, itu bagian yang perlu dipelajari berikutnya.
