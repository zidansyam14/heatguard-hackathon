# HeatGuard design notes

## Concept

A wildfire command center with one idea at its core: the fire danger sign that stands at park entrances. The calculator is that sign, with a needle. The heading typeface, National Park, is modeled on routed wooden park signs. Contour lines behind the header refer to the hills south of Bogor.

Dark surfaces hold instruments (map, controls, table). Sand surfaces hold the things a person must act on (the danger sign, the wildfire steps).

## Color

Defined as CSS variables at the top of `assets/gaya.css`. The four risk colors are also in `KELAS` in `tampilan.py`, for the map and chart.

| Role | Color |
| --- | --- |
| Page | `#0F1A16` deep pine |
| Panels | `#16241E` |
| Text on dark, paper surfaces | `#E9E0CB` sand |
| Buttons, active tab, HIGH | `#F07428` ember |
| EXTREME | `#DB3B2B` |
| MODERATE | `#EBCB5E` |
| LOW | `#83B07E` |

A risk color always appears with its word or a legend, so meaning never depends on color alone.

## Type

| Use | Font |
| --- | --- |
| Headings, tabs, sign | National Park |
| Body text | Atkinson Hyperlegible Next, designed for readers with low vision |
| Readings | Atkinson Hyperlegible Mono |

## What changed in the interface

- The first line names the most dangerous location, with its index, temperature and humidity.
- The map is the largest element. Dot color and glow size show risk, a sand ring marks citizen reports, and hovering shows the details. Coordinate lines are drawn by the app.
- The report form sits beside the map, uses sliders for estimates, and confirms the risk level after submission.
- The temperature chart is sorted, labeled and colored by risk level.
- A risk level panel shows each class, its limits and the locations in it.
- The table now has latitude, longitude, index and timestamp.
- The calculator has an animated danger sign and shows the calculation with the current numbers.
- The calculator always says whether its values are manual or from Open-Meteo.
- The guide has tap-to-call numbers, numbered wildfire steps, a smoke direction diagram and a midday heat band.
- Columns stack below 1000 px, and all three tabs fit on a phone. Animations stop when the device asks for reduced motion.

## Notes for the backend developer

`logika.py` and `ambil_cuaca()` are unchanged.

Please check:

1. Reports have a new column, `Waktu`, with the time in WIB (UTC+7). The interface needs it for the timestamp.
2. `WARNA` in `logika.py` is no longer used by `app.py`. `tes_logika.py` still checks it, so it was left in place.
3. If the class limits in `tentukan_status()` change, also update the limits written in `KELAS` and the dial in `sudut_jarum()`.
4. The sliders accept 15 to 55 °C and 5 to 100% humidity. If other cities are added, limit the Open-Meteo values to that range before storing them.

Optional:

5. To show wind, add `wind_speed_10m` to the Open-Meteo request. The Ångström index does not use wind, so it could only be shown as extra information.
6. Reports disappear on refresh. Keeping them needs a file or database.

## Emergency numbers

112, 113, 119 and 117 are listed by [Indonesia Baik](https://indonesiabaik.id/infografis/nomor-telepon-darurat-saat-kondisi-gawat) and [Katadata, 5 November 2026](https://katadata.co.id/lifestyle/varia/6aebb816dc64c/daftar-nomor-darurat-indonesia-yang-bisa-dihubungi-saat-siaga-darurat). Check them again before the final.
