# Weather Information Website (MCA Mini Project)

A beginner-friendly, responsive weather dashboard built with **Python Flask**, **HTML5**, **CSS3**, and **JavaScript**, powered exclusively by the free **Open-Meteo Geocoding API** and **Open-Meteo Weather Forecast API** (no API key or paid subscription required).

---

## 1. Features

- **Worldwide City Search:** Finds cities across the globe using Open-Meteo's Geocoding API and displays city name, state/region, country, and coordinates.
- **Current Weather Dashboard:** Shows temperature (°C), weather condition, inline SVG weather icon, feels-like temperature, relative humidity (%), wind speed (km/h), precipitation (mm), and local date/time with timezone.
- **WMO Weather Code Support:** Identifies Clear sky, Mainly clear, Partly cloudy, Overcast, Fog, Drizzle, Rain, Snow, and Thunderstorm — with dedicated day/night icons and themes.
- **24-Hour Hourly Forecast:** Horizontally scrollable hourly strip showing local time (`Now`, `10 PM`, …), weather icons, precipitation probability (%), and temperature (°C) with arrow scroll buttons.
- **7-Day Forecast:** Daily rows displaying day and date, weather icon, condition label, minimum & maximum temperature, and a visual temperature range bar.
- **Dynamic Backgrounds & Modern UI:** Glassmorphism weather cards, smooth hover effects, subtle CSS animations (`prefers-reduced-motion` aware), and dynamic color themes driven by weather conditions and day/night status.
- **Robust Error Handling:** Handles empty search fields, invalid cities, network failures, API timeouts (`10s`), and malformed responses — **never** displays fake weather data when an API fails.
- **Loading Indicator:** Displays a loading overlay while fetching weather data from Flask/Open-Meteo.

---

## 2. Technology Stack

| Layer | Technology |
| --- | --- |
| Backend | Python, Flask (`3.1.3`), Requests (`2.34.2`) |
| Templates | Jinja2 (built into Flask) |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| External APIs | Open-Meteo Geocoding API & Weather Forecast API |
| Units | Celsius (`°C`), km/h, mm |

---

## 3. Project Folder Structure

```text
Weather_Website/
├── venv/                  # Python virtual environment
├── app.py                 # Flask route, Open-Meteo API calls, WMO mapping
├── requirements.txt       # Python dependencies (Flask, requests)
├── README.md              # Project guide, API notes & testing steps
├── templates/
│   └── index.html         # Jinja2 HTML template + inline SVG weather icons
└── static/
    ├── css/
    │   └── style.css      # Dynamic themes, glassmorphism UI, responsive layout
    ├── js/
    │   └── script.js      # Validation, loading overlay, hourly scroll controls
    └── images/            # Reserved for optional images/assets
```

---

## 4. Installation & Setup (Windows)

Open **PowerShell** inside the project folder (`d:\MCA_MINI PROJECTS\Weather_Website`).

### Option A: Use the existing `venv` (already configured)
```powershell
.\venv\Scripts\Activate.ps1
```

### Option B: Fresh virtual environment (if moving to another PC)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

> If PowerShell blocks script activation, run:
> `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`
> Alternatively, call `.\venv\Scripts\python.exe` directly without activating.

---

## 5. How to Run the Project

```powershell
.\venv\Scripts\Activate.ps1
python app.py
```

Or without activating:
```powershell
.\venv\Scripts\python.exe app.py
```

Then open your browser and visit:
```text
http://127.0.0.1:5000
```

Press `Ctrl + C` in the terminal to stop the server.

---

## 6. Explanation of Each Important File

### `app.py` (Backend)
- **`WMO_WEATHER_CODES` & `describe_weather_code(code, is_day)`:** Maps Open-Meteo numeric WMO weather codes (e.g., `0` → Clear sky, `63` → Moderate rain, `95` → Thunderstorm) to readable labels, SVG icon keys (switching to moon variants at night), and CSS theme names.
- **`get_coordinates(city_name)`:** Calls the Open-Meteo Geocoding API (`count=1`, `language=en`, `timeout=10`). Raises `WeatherServiceError` if the city isn't found or the API fails.
- **`get_weather_data(latitude, longitude)`:** Calls the Open-Meteo Forecast API with `temperature_unit=celsius`, `wind_speed_unit=kmh`, `precipitation_unit=mm`, `timezone=auto`, and `forecast_days=7`.
- **`build_weather_view(location, raw_data)`:** Processes raw JSON into clean dictionaries for Jinja2 — current stats, the next **24 hours** starting at the city's current local hour, and the **7-day forecast** with relative range bar percentages.
- **`index()` (`GET /`):**
  - Visiting `/` with no query shows a clean welcome/search screen with quick-search chips.
  - Submitting an empty `?city=` shows a validation error.
  - Submitting a valid city renders the full weather dashboard.

### `templates/index.html` (Frontend Template)
- Defines a reusable Jinja2 macro `weather_icon(icon_name, size_class)` rendering crisp inline SVG icons for every WMO weather category (no external icon CDN required).
- Switches dynamically between the **welcome screen** and the **weather dashboard**.
- Sets `<body class="theme-{{ theme }}">` so the background updates automatically based on current weather and day/night state.
- Includes the loading overlay, error banners, and **Open-Meteo attribution** in the footer.

### `static/css/style.css` (Styling & Dynamic Themes)
- Defines dynamic gradient themes for clear day/night, cloudy day/night, overcast, fog, rain/drizzle, snow, and thunderstorm.
- Uses CSS Grid, Flexbox, glassmorphism cards, subtle animations (`fadeSlideUp`, `floatSlow`, `spin`), and responsive breakpoints (`860px`, `680px`, `440px`).

### `static/js/script.js` (Interactivity)
- Prevents blank form submissions and shows instant inline feedback.
- Displays the loading overlay while fetching weather data from Flask (and clears it automatically on browser Back navigation via `pageshow`).
- Powers the search input clear (`×`) button and left/right scroll buttons on the hourly forecast strip.

---

## 7. Open-Meteo API Integration Explained

1. **Step 1 — Geocoding API (City Name → Coordinates)**
   ```text
   https://geocoding-api.open-meteo.com/v1/search?name=Mumbai&count=1&language=en&format=json
   ```
   Returns `name`, `admin1` (state/region), `country`, `latitude`, and `longitude`.

2. **Step 2 — Weather Forecast API (Coordinates → Weather Data)**
   ```text
   https://api.open-meteo.com/v1/forecast?latitude=19.08&longitude=72.88&current=temperature_2m,relative_humidity_2m,apparent_temperature,is_day,precipitation,weather_code,wind_speed_10m&hourly=temperature_2m,precipitation_probability,weather_code,is_day&daily=weather_code,temperature_2m_max,temperature_2m_min&temperature_unit=celsius&wind_speed_unit=kmh&precipitation_unit=mm&timezone=auto&forecast_days=7
   ```
   Returns structured JSON for current conditions, hourly forecasts, and 7-day daily forecasts — localized to the city's timezone automatically (`timezone=auto`).

---

## 8. Testing Checklist

1. **Welcome Screen:** Open `http://127.0.0.1:5000/` and verify the clean search screen and quick-search city chips appear without any error banner.
2. **Valid Cities Worldwide:** Search `Mumbai`, `New Delhi`, `London`, `Tokyo`, `New York`, and `Sydney`. Verify city/country, °C temperature, local time, weather icon, dynamic background, 24 hourly cards (`Now` first), and 7 daily rows.
3. **Empty Search Validation:** Click **Get Weather** with an empty input box — verify the inline error message appears immediately without reloading. Also test navigating directly to `http://127.0.0.1:5000/?city=` to confirm backend validation works.
4. **Invalid City Handling:** Search `ZzzNonExistentCity99999` — verify a friendly "could not be found" error displays with **no** fake weather card.
5. **Loading Indicator:** Watch for the loading overlay when searching a city or clicking a quick-search chip, then press the browser **Back** button and confirm the overlay is hidden.
6. **Responsive Layout:** Resize the browser window (or use DevTools Device Toolbar) across desktop (`1280px`), tablet (`768px`), and mobile (`375px`) widths to verify zero horizontal page overflow.
7. **Offline / Error Handling:** Temporarily disconnect internet and search a city — verify a clear connection error appears with no fake data.

---

## 9. Attribution

Weather and geocoding data provided by **[Open-Meteo](https://open-meteo.com/)** (free open-source weather API, no API key required).
- [Open-Meteo Weather Forecast API Documentation](https://open-meteo.com/en/docs)
- [Open-Meteo Geocoding API Documentation](https://open-meteo.com/en/docs/geocoding-api)
