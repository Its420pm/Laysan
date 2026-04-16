import requests
from datetime import datetime

# ── Get user location from IP ─────────────────────────────────────────────────

def get_location() -> dict:
    """
    Detects current city/country from IP address.
    Returns dict with city, region, country, lat, lon.
    No API key needed.
    """
    try:
        resp = requests.get("http://ip-api.com/json/", timeout=5)
        data = resp.json()
        if data.get("status") == "success":
            return {
                "city":    data.get("city", "Unknown"),
                "region":  data.get("regionName", ""),
                "country": data.get("country", ""),
                "lat":     data.get("lat", 0),
                "lon":     data.get("lon", 0),
            }
    except Exception as e:
        print(f"   ❌ Location error: {e}")

    # Fallback: hardcode your city to Shymkent
    return {
        "city":    "Shymkent",
        "region":  "Turkestan",
        "country": "Kazakhstan",
        "lat":     42.3,
        "lon":     69.6,
    }


# ── Weather ───────────────────────────────────────────────────────────────────

def get_weather(city: str = None) -> str:
    """
    Gets current weather using wttr.in — no API key needed.
    Returns a short spoken summary.
    """
    if not city:
        loc = get_location()
        city = loc["city"]

    try:
        url = f"https://wttr.in/{urllib.parse.quote(city)}?format=j1"
        resp = requests.get(url, timeout=6)
        data = resp.json()

        current = data["current_condition"][0]
        temp_c       = current["temp_C"]
        description  = current["weatherDesc"][0]["value"]

        return f"{description}, {temp_c}°C."

    except Exception as e:
        print(f"   ❌ Weather error: {e}")
        return f"Can't get weather."


def get_forecast(city: str = None) -> str:
    """3-day forecast summary."""
    if not city:
        loc = get_location()
        city = loc["city"]

    try:
        url = f"https://wttr.in/{urllib.parse.quote(city)}?format=j1"
        resp = requests.get(url, timeout=6)
        data = resp.json()

        days = data["weather"][:3]
        parts = []
        for day in days:
            max_c    = day["maxtempC"]
            min_c    = day["mintempC"]
            parts.append(f"{min_c}–{max_c}°C")

        return "Forecast: " + ", ".join(parts) + "."

    except Exception as e:
        print(f"   ❌ Forecast error: {e}")
        return f"Can't get forecast."


# ── Time & date ───────────────────────────────────────────────────────────────

def get_time() -> str:
    now = datetime.now()
    
    return f"It's {now.strftime('%H:%M')} right now."


def get_date() -> str:
    now = datetime.now()
    return f"Today is {now.strftime('%A, %d %B %Y')}."


# ── Main handler ──────────────────────────────────────────────────────────────

import urllib.parse

def handle_location(d: dict) -> str:
    action = d.get("action", "").lower()
    city   = d.get("city", None)

    if action == "weather":
        return get_weather(city)

    elif action == "forecast":
        return get_forecast(city)

    elif action == "time":
        return get_time()

    elif action == "date":
        return get_date()

    elif action == "where":
        loc = get_location()
        return f"You're in {loc['city']}."

    return "Couldn't understand."


# ── Wrapper for router ────────────────────────────────────────────────────────

def handle(action: dict) -> str:
    """Wrapper function called from router"""
    return handle_location(action)