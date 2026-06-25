# Weather_App_-CLI-

Intern ID: CITS5313

Full Name: J.S.KRITHIKA

No. of Weeks: 4 Weeks

Project Name: Weather CLI Application

Project Scope: Develop a Python-based command-line weather application that provides real-time weather information, hourly forecasts, and 7-day forecasts for cities worldwide. The application automatically retrieves weather data using Open-Meteo APIs, displays temperature, humidity, wind, pressure, and UV index information, and presents results through a colorful, user-friendly terminal interface without requiring an API key.


# 🌤️ Weather CLI

A colorful command-line weather application powered by the Open-Meteo API. Get current weather conditions, hourly forecasts, and 7-day forecasts directly from your terminal — no API key required.
---

## ✨ Features

- 🌍 Search weather by city name
- 🌡️ Current temperature and "feels like" temperature
- 💧 Relative humidity
- 🌬️ Wind speed and direction
- 🏔️ Surface pressure
- ☀️ UV Index with severity labels
- 📅 7-Day weather forecast
- 🕐 24-Hour forecast
- 🎨 Colorized terminal output
- 😀 Weather condition emojis
- 🔑 No API key required
- 🌐 Automatic timezone detection

---

### Current Weather

```text
────────────────────────────────────────────────────
🌍 Chennai, Tamil Nadu, India
Asia/Kolkata · Thu 25 Jun 2026 15:07
────────────────────────────────────────────────────

🌤️ Mainly clear

Temperature  +36.3°C  feels like +41.0°C
Humidity     45%
Wind         6 km/h ↙ (229°)
Pressure     1001 hPa
UV Index     4.2 Moderate
────────────────────────────────────────────────────
```

### 7-Day Forecast

```text
📅 7-Day Forecast — Chennai

Day         Condition             High    Low   Rain    Wind
------------------------------------------------------------
Today       🌤️ Mainly clear      +36°C  +28°C  0.0mm  12km/h
Tomorrow    ⛅ Partly cloudy     +35°C  +27°C  0.2mm  14km/h
Sat         🌧️ Moderate rain    +33°C  +26°C  5.6mm  18km/h
```

---


## ▶️ Usage

### Interactive Mode

```bash
python weatherapp.py
```

Output:

```text
Enter city name:
```

---

### Current Weather

```bash
python weatherapp.py Chennai
```

---

### 7-Day Forecast

```bash
python weatherapp.py Chennai --forecast
```

or

```bash
python weatherapp.py Chennai -f
```

---

### 24-Hour Forecast

```bash
python weatherapp.py Chennai --hourly
```

or

```bash
python weatherapp.py Chennai -H
```

---


## 🛠 Command-Line Options

| Option | Description |
|----------|-------------|
| `-f` | Show 7-day forecast |
| `--forecast` | Show 7-day forecast |
| `-H` | Show 24-hour forecast |
| `--hourly` | Show 24-hour forecast |
| `-a` | Show current + forecast + hourly |
| `--all` | Show all available weather information |
| `-h` | Show help menu |
| `--help` | Show help menu |

---

## 📡 Data Sources

### Geocoding

Used to convert city names into coordinates.

```text
https://geocoding-api.open-meteo.com
```

### Weather Data

Weather forecasts and current conditions.

```text
https://api.open-meteo.com
```

The application uses:

- Temperature
- Apparent Temperature
- Humidity
- Wind Speed
- Wind Direction
- Surface Pressure
- UV Index
- Weather Codes

---

## 🌦 Weather Code Mapping

| Code | Condition |
|--------|------------|
| 0 | Clear Sky |
| 1 | Mainly Clear |
| 2 | Partly Cloudy |
| 3 | Overcast |
| 45 | Fog |
| 51 | Light Drizzle |
| 61 | Slight Rain |
| 63 | Moderate Rain |
| 65 | Heavy Rain |
| 71 | Slight Snow |
| 80 | Rain Showers |
| 95 | Thunderstorm |

See Open-Meteo documentation for the complete WMO weather code list.

---

## 🎨 Color Scheme

| Color | Meaning |
|---------|----------|
| Blue | Cold temperatures |
| Cyan | Cool temperatures |
| Green | Mild temperatures |
| Yellow | Warm temperatures |
| Red | Hot temperatures |
| Magenta | Pressure / Extreme UV |

Temperature coloring:

```text
≤ 0°C     Blue
≤ 10°C    Cyan
≤ 20°C    Green
≤ 30°C    Yellow
> 30°C    Red
```


---

## 🔧 How It Works

### Step 1 — Geocoding

User enters a city name:

```text
Chennai
```

The app sends a request to:

```http
https://geocoding-api.open-meteo.com/v1/search
```

Response:

```json
{
  "latitude": 13.0878,
  "longitude": 80.2785
}
```

---

### Step 2 — Weather Retrieval

Coordinates are used to fetch weather:

```http
https://api.open-meteo.com/v1/forecast
```

The API returns:

- Current weather
- Hourly forecasts
- Daily forecasts

---

### Step 3 — Formatting

The app:

- Maps WMO weather codes
- Applies ANSI colors
- Adds weather emojis
- Displays a formatted dashboard

---


##  Future Improvements

- Air Quality Index (AQI)
- Sunrise / Sunset times
- Dynamic terminal sizing
- Weather alerts
- Multi-city support
- Temperature unit switching (°C / °F)
- Interactive TUI mode
- Weather maps

---





