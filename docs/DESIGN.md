# HeatGuard design notes

## Concept

A wildfire command center with one idea at its core: the fire danger sign that stands at park entrances. The calculator is that sign, with a needle. The heading typeface, National Park, is modeled on routed wooden park signs. Contour lines behind the header refer to the hills south of Bogor.

Dark surfaces hold instruments (map, controls, table). Sand surfaces hold the things a person must act on (the danger sign, the wildfire steps).

## Color

Green, yellow, orange and red mean danger, and nothing else. Buttons, tabs, sliders and the temperature bars are neutral, so a colored spot on the screen always carries information.

The risk colors are in `KELAS` in `tampilan.py`. The other colors are CSS variables at the top of `assets/gaya.css`.

| Role | Color |
| --- | --- |
| Page | `#0F1A16` deep pine |
| Panels | `#16241E` |
| Text on dark, controls, paper surfaces | `#E9E0CB` sand |
| Secondary text, temperature bars | `#A9B7AB` |
| EXTREME | `#DB3B2B` |
| HIGH | `#F07428` |
| MODERATE | `#EBCB5E` |
| LOW | `#83B07E` |

A risk color always appears with its word or a legend. The glow at the top right of the page takes the color of the highest danger on the map.

## Type

| Use | Font |
| --- | --- |
| Headings, tabs, sign | National Park |
| Body text | Atkinson Hyperlegible Next, designed for readers with low vision |
| Readings | Atkinson Hyperlegible Mono |

Five sizes: 14, 16, 20, 28 and 36 px. The calculator result is the one exception, at 72 px. Spacing follows steps of 8 px.

## Main interface decisions

- The first line names the most dangerous location. The map starts directly below it.
- The base map is dimmed, so the reported places stand out from the street names.
- "Why each place has its risk level" plots temperature against humidity over the four danger zones. It shows why Ciawi, although hotter, is safer than Tanah Sareal. The zones are calculated by calling `logika.py`, so they follow any change made there.
- After a report is sent, the message above the button gives its risk level and rank, and the new point gets a ring and a "New" label. On small screens the message links to the map.
- On small screens the danger sign sits above the sliders, so the needle is visible while a slider moves.
- The calculator always says whether its values are manual or from Open-Meteo.
- The guide has tap-to-call numbers, numbered wildfire steps, a smoke direction diagram and a midday heat band.
- Columns stack below 1000 px. Animations stop when the device asks for reduced motion.

## Design review, 29 December 2026

| Problem found | Change |
| --- | --- |
| On a 1366 x 768 laptop the map started 341 px down, and the submit button was cut off | Compact header and one-line headline. The map starts at 216 px and the whole form fits |
| Orange meant both "HIGH risk" and "clickable" | Controls became neutral |
| The temperature bars were colored by a different variable, and the risk level list repeated the map legend | One neutral temperature chart, and a new chart that explains the risk levels |
| The confirmation appeared below the screen edge, and on phones the dial and sliders did not fit on one screen | Confirmation above the button, new point highlighted, dial above the sliders |
| Nearly identical text sizes, such as 14.4, 14.7, 15.0 and 15.2 px | Five fixed sizes |

## Notes for the backend developer

`logika.py` and `ambil_cuaca()` are unchanged.

Please check:

1. Reports have a new column, `Waktu`, with the time in WIB (UTC+7). The interface needs it for the timestamp.
2. `WARNA` in `logika.py` is no longer used by `app.py`. `tes_logika.py` still checks it, so it was left in place.
3. If the class limits in `tentukan_status()` change, also update the dial in `sudut_jarum()` and its labels in `papan_bahaya()`. The risk chart updates itself.
4. The sliders accept 15 to 55 °C and 5 to 100% humidity. If other cities are added, limit the Open-Meteo values to that range before storing them.

Optional:

5. To show wind, add `wind_speed_10m` to the Open-Meteo request. The Ångström index does not use wind, so it could only be shown as extra information.
6. Reports disappear on refresh. Keeping them needs a file or database.

## Emergency numbers

112, 113, 119 and 117 are listed by [Indonesia Baik](https://indonesiabaik.id/infografis/nomor-telepon-darurat-saat-kondisi-gawat) and [Katadata, 5 November 2026](https://katadata.co.id/lifestyle/varia/6aebb816dc64c/daftar-nomor-darurat-indonesia-yang-bisa-dihubungi-saat-siaga-darurat). Check them again before the final.
