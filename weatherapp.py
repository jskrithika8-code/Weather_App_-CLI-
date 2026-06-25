#!/usr/bin/env python3
"""
weather.py — A colorful CLI weather app using Open-Meteo (no API key needed)
"""

import sys
import json
import argparse
import urllib.request
import urllib.parse
from datetime import datetime


# ── ANSI colors ────────────────────────────────────────────────────────────────
R  = "\033[0m"
B  = "\033[1m"
CY = "\033[96m"
GR = "\033[92m"
YL = "\033[93m"
RD = "\033[91m"
BL = "\033[94m"
MG = "\033[95m"
DM = "\033[2m"


def fetch(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=10) as r:
        return json.loads(r.read())


def geocode(city: str) -> dict:
    q   = urllib.parse.quote(city)
    url = f"https://geocoding-api.open-meteo.com/v1/search?name={q}&count=1&language=en&format=json"
    data = fetch(url)
    if not data.get("results"):
        print(f"{RD}✗ City not found: '{city}'{R}")
        sys.exit(1)
    return data["results"][0]


WMO = {
    0:  ("Clear sky",           "☀️ "),
    1:  ("Mainly clear",        "🌤️ "),
    2:  ("Partly cloudy",       "⛅ "),
    3:  ("Overcast",            "☁️ "),
    45: ("Fog",                 "🌫️ "),
    48: ("Icy fog",             "🌫️ "),
    51: ("Light drizzle",       "🌦️ "),
    53: ("Moderate drizzle",    "🌦️ "),
    55: ("Dense drizzle",       "🌧️ "),
    61: ("Slight rain",         "🌧️ "),
    63: ("Moderate rain",       "🌧️ "),
    65: ("Heavy rain",          "🌧️ "),
    71: ("Slight snow",         "🌨️ "),
    73: ("Moderate snow",       "❄️ "),
    75: ("Heavy snow",          "❄️ "),
    77: ("Snow grains",         "🌨️ "),
    80: ("Slight showers",      "🌦️ "),
    81: ("Moderate showers",    "🌧️ "),
    82: ("Violent showers",     "⛈️ "),
    85: ("Slight snow showers", "🌨️ "),
    86: ("Heavy snow showers",  "❄️ "),
    95: ("Thunderstorm",        "⛈️ "),
    96: ("Thunderstorm + hail", "⛈️ "),
    99: ("Thunderstorm + hail", "⛈️ "),
}

def wmo(code: int):
    return WMO.get(code, ("Unknown", "❓"))

def temp_color(t: float) -> str:
    if t <= 0:  return BL
    if t <= 10: return CY
    if t <= 20: return GR
    if t <= 30: return YL
    return RD

def wind_dir(deg: float) -> str:
    arrows = ["↑","↗","→","↘","↓","↙","←","↖"]
    return arrows[round(deg / 45) % 8]

def uv_label(uv: float) -> str:
    if uv < 3:  return f"{GR}{uv:.1f}  Low{R}"
    if uv < 6:  return f"{YL}{uv:.1f}  Moderate{R}"
    if uv < 8:  return f"\033[38;5;214m{uv:.1f}  High{R}"
    if uv < 11: return f"{RD}{uv:.1f}  Very High{R}"
    return f"{MG}{uv:.1f}  Extreme{R}"


def show_current(loc: dict):
    lat, lon = loc["latitude"], loc["longitude"]
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        f"&current=temperature_2m,relative_humidity_2m,apparent_temperature,"
        f"weather_code,wind_speed_10m,wind_direction_10m,surface_pressure,uv_index"
        f"&wind_speed_unit=kmh&timezone=auto"
    )
    d  = fetch(url)
    c  = d["current"]
    t  = c["temperature_2m"]
    at = c["apparent_temperature"]
    rh = c["relative_humidity_2m"]
    ws = c["wind_speed_10m"]
    wd = c["wind_direction_10m"]
    pr = c["surface_pressure"]
    uv = c["uv_index"]
    desc, emoji = wmo(c["weather_code"])
    place = f"{loc.get('name','')}, {loc.get('admin1','')}, {loc.get('country','')}".strip(", ")
    now   = datetime.now().strftime("%a %d %b %Y  %H:%M")
    width = 52

    print()
    print(f"{CY}{B}{'─'*width}{R}")
    print(f"{CY}{B}  🌍  {place}{R}")
    print(f"{DM}  {d.get('timezone','')}  ·  {now}{R}")
    print(f"{CY}{'─'*width}{R}")
    print(f"  {emoji} {B}{desc}{R}")
    print()
    print(f"  {B}Temperature  {temp_color(t)}{t:+.1f}°C{R}  {DM}feels like {temp_color(at)}{at:+.1f}°C{R}")
    print(f"  {B}Humidity     {GR}{rh}%{R}")
    print(f"  {B}Wind         {YL}{ws:.0f} km/h {wind_dir(wd)}{R}  {DM}({wd:.0f}°){R}")
    print(f"  {B}Pressure     {MG}{pr:.0f} hPa{R}")
    print(f"  {B}UV Index     {uv_label(uv)}{R}")
    print(f"{CY}{'─'*width}{R}")
    print()


def show_forecast(loc: dict):
    lat, lon = loc["latitude"], loc["longitude"]
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        f"&daily=weather_code,temperature_2m_max,temperature_2m_min,"
        f"precipitation_sum,wind_speed_10m_max,uv_index_max"
        f"&wind_speed_unit=kmh&timezone=auto"
    )
    d    = fetch(url)
    days = d["daily"]
    name = loc.get("name","")
    width = 64

    print()
    print(f"{CY}{B}{'─'*width}{R}")
    print(f"{CY}{B}  📅  7-Day Forecast — {name}{R}")
    print(f"{CY}{'─'*width}{R}")
    print(f"{DM}  {'Day':<10}  {'':2} {'Condition':<18}  {'High':>5}  {'Low':>5}  {'Rain':>5}  {'Wind':>7}{R}")
    print(f"{DM}  {'─'*60}{R}")

    for i in range(len(days["time"])):
        date  = datetime.strptime(days["time"][i], "%Y-%m-%d")
        # ✅ Windows-safe date formatting (no %-d)
        label = "Today    " if i == 0 else ("Tomorrow " if i == 1 else date.strftime("%a %d %b"))
        desc, emoji = wmo(days["weather_code"][i])
        hi   = days["temperature_2m_max"][i]
        lo   = days["temperature_2m_min"][i]
        rain = days["precipitation_sum"][i]
        wind = days["wind_speed_10m_max"][i]
        rc   = BL if rain > 0 else DM
        print(
            f"  {B}{label:<9}{R}  {emoji} {desc:<18}"
            f"  {temp_color(hi)}{hi:>+5.1f}°{R}"
            f"  {temp_color(lo)}{lo:>+5.1f}°{R}"
            f"  {rc}{rain:>4.1f}mm{R}"
            f"  {YL}{wind:>4.0f}km/h{R}"
        )

    print(f"{CY}{'─'*width}{R}")
    print()


def show_hourly(loc: dict):
    lat, lon = loc["latitude"], loc["longitude"]
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        f"&hourly=temperature_2m,weather_code,precipitation_probability,wind_speed_10m"
        f"&wind_speed_unit=kmh&timezone=auto&forecast_hours=24"
    )
    d    = fetch(url)
    h    = d["hourly"]
    name = loc.get("name","")
    width = 62

    print()
    print(f"{CY}{B}{'─'*width}{R}")
    print(f"{CY}{B}  🕐  Hourly Forecast (next 24 h) — {name}{R}")
    print(f"{CY}{'─'*width}{R}")
    print(f"{DM}  {'Time':<8}  {'':2} {'Condition':<18}  {'Temp':>5}  {'Rain%':>5}  {'Wind':>7}{R}")
    print(f"{DM}  {'─'*58}{R}")

    for i in range(min(24, len(h["time"]))):
        t_dt  = datetime.strptime(h["time"][i], "%Y-%m-%dT%H:%M")
        temp  = h["temperature_2m"][i]
        rp    = h["precipitation_probability"][i]
        ws    = h["wind_speed_10m"][i]
        desc, emoji = wmo(h["weather_code"][i])
        rc = BL if rp >= 40 else (DM if rp < 20 else YL)
        print(
            f"  {B}{t_dt.strftime('%H:%M')}{R}     {emoji} {desc:<18}"
            f"  {temp_color(temp)}{temp:>+5.1f}°{R}"
            f"  {rc}{rp:>4}%{R}"
            f"  {YL}{ws:>4.0f}km/h{R}"
        )

    print(f"{CY}{'─'*width}{R}")
    print()


def main():
    parser = argparse.ArgumentParser(
        prog="weather",
        description="🌤️  CLI Weather App powered by Open-Meteo (no API key needed)",
    )
    parser.add_argument("city", nargs="?", help="City name (e.g. 'Paris' or 'New York')")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--forecast", "-f", action="store_true", help="Show 7-day forecast")
    group.add_argument("--hourly",   "-H", action="store_true", help="Show 24-hour forecast")
    group.add_argument("--all",      "-a", action="store_true", help="Show current + forecast + hourly")
    args = parser.parse_args()

    city = args.city
    if not city:
        try:
            city = input(f"{CY}Enter city name: {R}").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            sys.exit(0)
    if not city:
        parser.print_help()
        sys.exit(1)

    loc = geocode(city)

    if args.all:
        show_current(loc)
        show_forecast(loc)
        show_hourly(loc)
    elif args.forecast:
        show_forecast(loc)
    elif args.hourly:
        show_hourly(loc)
    else:
        show_current(loc)


if __name__ == "__main__":
    main()
