# HeatGuard

A small web app about extreme heat and wildfires, built with Python and Streamlit.
It shows fire-weather danger on a map, accepts hot spot reports, and explains what to do.

Made as practice for the Genius Olympiad coding final (theme: Extreme Heat & Wildfires).

![Map and reports tab](docs/map.png)

![Risk calculator tab](docs/calculator.png)

## Features

- **Map & Reports:** danger map, report form, a chart that explains each risk level, temperature chart, and table
- **Calculator:** Ångström fire danger index, with current Bogor weather from Open-Meteo
- **Emergency Guide:** short steps for extreme heat, fire, and smoke

## Run it

Windows:

```powershell
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m streamlit run app.py
```

Linux or macOS:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

## Files

| File | Purpose |
| --- | --- |
| `app.py` | The app: layout, form, map, weather |
| `tampilan.py` | The look: map, chart, danger dial, guide |
| `assets/gaya.css` | All CSS, with the color variables at the top |
| `static/` | Fonts, stored locally so they load without internet |
| `docs/DESIGN.md` | Design system, UI changes, notes for the backend |
| `logika.py` | The calculation, with no interface code |
| `belajar.py` | Interactive learning page (Indonesian) |
| `BELAJAR.md` | Study guide (Indonesian) |
| `tes_logika.py` | Tests for the calculation |

## How the danger level works

`index = humidity / 20 + (27 - temperature) / 10`. A lower index means higher danger.

| Index | Level in this app |
| --- | --- |
| 2.0 or less | EXTREME |
| Above 2.0, up to 2.5 | HIGH |
| Above 2.5, up to 4.0 | MODERATE |
| Above 4.0 | LOW |

Formula and thresholds: [Semenova, Geophysica 60(1), 2025](https://www.geophysica.fi/pdf/geophysica_2025_60_1_003_semenova.pdf).

## Limitations

- The four starting locations use **simulated** data.
- The index comes from Sweden, ignores wind, and is meant for readings taken at 13:00. It has not been checked for Indonesia.
- Open-Meteo gives weather model data, not local sensor readings.
- Reports live in one browser session. They disappear on refresh and other users cannot see them.
- The app does not detect fires. Always follow BPBD and other official instructions.

## Tech stack

Python, Streamlit (1.52 or newer), pandas, requests, [Open-Meteo API](https://open-meteo.com/en/docs).

Map tiles: OpenStreetMap contributors and CARTO. Fonts: National Park and Atkinson Hyperlegible, both under the SIL Open Font License (license files in `static/`).

## Use of AI

Claude (Anthropic).

