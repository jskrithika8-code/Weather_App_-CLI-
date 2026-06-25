#!/usr/bin/env python3
"""
weather.py — A colorful CLI weather app using Open-Meteo (no API key needed)
Usage:
    python weather.py                    # prompts for city
    python weather.py "London"
    python weather.py "Tokyo" --forecast # 7-day forecast
    python weather.py --help
"""

import sys
import json
import argparse
import urllib.request
import urllib.parse
from datetime import datetime, timedelta


# ── ANSI colors ────────────────────────────────────────────────────────────────
R  = "\033[0m"          # reset
B  = "\033[1m"          # bold
CY = "\033[96m"         # cyan
GR = "\033[92m"         # green
YL = "\033[93m"         # yellow
RD = "\033[91m"         # red
BL = "\033[94m"         # blue
MG = "\033[95m"         # magenta
DM = "\033[2m"          # dim


def fetch(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=10) as r:
        return json.loads(r.read())


# ── Geocoding via Open-Meteo's geocoding API ───────────────────────────────────
def geocode(city: str) -> dict:
    q   = urllib.parse.quote(city)
    url = f"https://geocoding-api.open-meteo.com/v1/search?name={q}&count=1&language=en&format=json"
    data = fetch(url)
    if not data.get("results"):
        print(f"{RD}✗ City not found: '{city}'{R}")
        sys.exit(1)
    return data["results"][0]


# ── WMO weather codes → description + emoji ───────────────────────────────────
WMO = {
    0: ("Clear sky",              "☀️ "),
    1: ("Mainly clear",           "🌤️ "),
    2: ("Partly cloudy",          "⛅ "),
    3: ("Overcast",               "☁️ "),
    45:("Fog",                    "🌫️ "),
    48:("Icy fog",                "🌫️ "),
    51:("Light drizzle",          "🌦️ "),
    53:("Moderate drizzle",       "🌦️ "),
    55:("Dense drizzle",          "🌧️ "),
    61:("Slight rain",            "🌧️ "),
    63:("Moderate rain",          "🌧️ "),
    65:("Heavy rain",             "🌧️ "),
    71:("Slight snow",            "🌨️ "),
    73:("Moderate snow",          "❄️ "),
    75:("Heavy snow",             "❄️ "),
    77:("Snow grains",            "🌨️ "),
    80:("Slight showers",         "🌦️ "),
    81:("Moderate showers",       "🌧️ "),
    82:("Violent showers",        "⛈️ "),
    85:("Slight snow showers",    "🌨️ "),
    86:("Heavy snow showers",     "❄️ "),
    95:("Thunderstorm",           "⛈️ "),
    96:("Thunderstorm + hail",    "⛈️ "),
    99:("Thunderstorm + hail",    "⛈️ "),
}

def wmo(code: int):
    return WMO.get(code, ("Unknown", "❓"))


# ── Feels-like colour ─────────────────────────────────────────────────────────
def temp_color(t: float) -> str:
    if t <= 0:   return BL
    if t <= 10:  return CY
    if t <= 20:  return GR
    if t <= 30:  return YL
    return RD


# ── Wind direction arrow ──────────────────────────────────────────────────────
def wind_dir(deg: float) -> str:
    arrows = ["↑","↗","→","↘","↓","↙","←","↖"]
    return arrows[round(deg / 45) % 8]


# ── Current weather ────────────────────────────────────────────────────────────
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
    code = c["weather_code"]
    desc, emoji = wmo(code)
    tc   = temp_color(t)
    atc  = temp_color(at)
    name = loc.get("name","")
    country = loc.get("country","")
    admin1  = loc.get("admin1","")
    place   = f"{name}, {admin1}, {country}".strip(", ")
    tz   = d.get("timezone","")
    now  = datetime.now().strftime("%a %d %b %Y  %H:%M")

    width = 52
    bar   = "─" * width

    print()
    print(f"{CY}{B}{'─'*width}{R}")
    print(f"{CY}{B}  🌍  {place}{R}")
    print(f"{DM}  {tz}  ·  {now}{R}")
    print(f"{CY}{bar}{R}")
    print(f"  {emoji} {B}{desc}{R}")
    print()
    print(f"  {B}Temperature  {tc}{t:+.1f}°C{R}  {DM}feels like {atc}{at:+.1f}°C{R}")
    print(f"  {B}Humidity     {GR}{rh}%{R}")
    print(f"  {B}Wind         {YL}{ws:.0f} km/h {wind_dir(wd)}{R}  {DM}({wd:.0f}°){R}")
    print(f"  {B}Pressure     {MG}{pr:.0f} hPa{R}")
    print(f"  {B}UV Index     {uv_label(uv)}{R}")
    print(f"{CY}{bar}{R}")
    print()


def uv_label(uv: float) -> str:
    if uv < 3:  return f"{GR}{uv:.1f}  Low{R}"
    if uv < 6:  return f"{YL}{uv:.1f}  Moderate{R}"
    if uv < 8:  return f"\033[38;5;214m{uv:.1f}  High{R}"
    if uv < 11: return f"{RD}{uv:.1f}  Very High{R}"
    return f"{MG}{uv:.1f}  Extreme{R}"


# ── 7-day forecast ─────────────────────────────────────────────────────────────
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
    n    = len(days["time"])
    name = loc.get("name","")

    width = 64
    print()
    print(f"{CY}{B}{'─'*width}{R}")
    print(f"{CY}{B}  📅  7-Day Forecast — {name}{R}")
    print(f"{CY}{'─'*width}{R}")
    header = f"  {'Day':<10}  {'':2} {'Condition':<18}  {'High':>5}  {'Low':>5}  {'Rain':>5}  {'Wind':>7}"
    print(f"{DM}{header}{R}")
    print(f"{DM}  {'─'*60}{R}")

    for i in range(n):
        date_str = days["time"][i]
        date     = datetime.strptime(date_str, "%Y-%m-%d")
        label    = "Today    " if i == 0 else ("Tomorrow " if i == 1 else date.strftime("%a %-d %b "))
        code     = days["weather_code"][i]
        desc, emoji = wmo(code)
        hi   = days["temperature_2m_max"][i]
        lo   = days["temperature_2m_min"][i]
        rain = days["precipitation_sum"][i]
        wind = days["wind_speed_10m_max"][i]
        hc   = temp_color(hi)
        lc   = temp_color(lo)
        rc   = BL if rain > 0 else DM
        print(
            f"  {B}{label}{R}  {emoji} {desc:<18}"
            f"  {hc}{hi:>+5.1f}°{R}"
            f"  {lc}{lo:>+5.1f}°{R}"
            f"  {rc}{rain:>4.1f}mm{R}"
            f"  {YL}{wind:>4.0f}km/h{R}"
        )

    print(f"{CY}{'─'*width}{R}")
    print()


# ── Hourly (next 24 h) ─────────────────────────────────────────────────────────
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
    header = f"  {'Time':<8}  {'':2} {'Condition':<18}  {'Temp':>5}  {'Rain%':>5}  {'Wind':>7}"
    print(f"{DM}{header}{R}")
    print(f"{DM}  {'─'*58}{R}")

    for i in range(min(24, len(h["time"]))):
        t_str = h["time"][i]
        t_dt  = datetime.strptime(t_str, "%Y-%m-%dT%H:%M")
        label = t_dt.strftime("%H:%M")
        temp  = h["temperature_2m"][i]
        code  = h["weather_code"][i]
        rp    = h["precipitation_probability"][i]
        ws    = h["wind_speed_10m"][i]
        desc, emoji = wmo(code)
        tc = temp_color(temp)
        rc = BL if rp >= 40 else (DM if rp < 20 else YL)
        print(
            f"  {B}{label}{R}     {emoji} {desc:<18}"
            f"  {tc}{temp:>+5.1f}°{R}"
            f"  {rc}{rp:>4}%{R}"
            f"  {YL}{ws:>4.0f}km/h{R}"
        )

    print(f"{CY}{'─'*width}{R}")
    print()


# ── CLI entry point ────────────────────────────────────────────────────────────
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
