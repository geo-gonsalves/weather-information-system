"""
Weather Information Website - Flask Backend
MCA Mini Project using Open-Meteo Geocoding & Weather Forecast APIs.
"""

from datetime import datetime
from flask import Flask, render_template, request
import requests

app = Flask(__name__)

# Open-Meteo API endpoints (100% free, no API key required)
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

# Timeout in seconds for external API calls so the app never hangs
REQUEST_TIMEOUT = 10

# Suggested cities shown on the welcome screen for quick exploration
SUGGESTED_CITIES = ["Mumbai", "New Delhi", "London", "Tokyo", "New York", "Sydney"]

# Mapping of Open-Meteo WMO weather interpretation codes to:
# (human-readable label, icon identifier, CSS theme name)
WMO_WEATHER_CODES = {
    0: ("Clear sky", "clear", "clear"),
    1: ("Mainly clear", "mainly-clear", "clear"),
    2: ("Partly cloudy", "partly-cloudy", "cloudy"),
    3: ("Overcast", "overcast", "overcast"),
    45: ("Fog", "fog", "fog"),
    48: ("Depositing rime fog", "fog", "fog"),
    51: ("Light drizzle", "drizzle", "rain"),
    53: ("Moderate drizzle", "drizzle", "rain"),
    55: ("Dense drizzle", "drizzle", "rain"),
    56: ("Light freezing drizzle", "drizzle", "snow"),
    57: ("Dense freezing drizzle", "drizzle", "snow"),
    61: ("Slight rain", "rain", "rain"),
    63: ("Moderate rain", "rain", "rain"),
    65: ("Heavy rain", "rain", "rain"),
    66: ("Light freezing rain", "rain", "snow"),
    67: ("Heavy freezing rain", "rain", "snow"),
    71: ("Slight snow fall", "snow", "snow"),
    73: ("Moderate snow fall", "snow", "snow"),
    75: ("Heavy snow fall", "snow", "snow"),
    77: ("Snow grains", "snow", "snow"),
    80: ("Slight rain showers", "rain", "rain"),
    81: ("Moderate rain showers", "rain", "rain"),
    82: ("Violent rain showers", "rain", "rain"),
    85: ("Slight snow showers", "snow", "snow"),
    86: ("Heavy snow showers", "snow", "snow"),
    95: ("Thunderstorm", "thunderstorm", "thunderstorm"),
    96: ("Thunderstorm with hail", "thunderstorm", "thunderstorm"),
    99: ("Severe thunderstorm with hail", "thunderstorm", "thunderstorm"),
}

# Icon keys that have dedicated night-time (moon) variants
NIGHT_ICON_VARIANTS = {
    "clear": "clear-night",
    "mainly-clear": "mainly-clear-night",
    "partly-cloudy": "partly-cloudy-night",
}


class WeatherServiceError(Exception):
    """Custom exception raised when geocoding or weather fetching fails."""


def describe_weather_code(code, is_day=True):
    """Convert a numeric WMO weather code into label, icon key, and CSS theme."""
    label, icon, theme = WMO_WEATHER_CODES.get(
        code, ("Unknown condition", "partly-cloudy", "cloudy")
    )

    if not is_day:
        icon = NIGHT_ICON_VARIANTS.get(icon, icon)
        if theme != "thunderstorm":
            theme = f"{theme}-night"

    return {"label": label, "icon": icon, "theme": theme}


def get_coordinates(city_name):
    """
    Search for a city worldwide using the Open-Meteo Geocoding API.
    Returns a dictionary containing coordinates, name, region, and country.
    Raises WeatherServiceError if the city is not found or the request fails.
    """
    params = {
        "name": city_name,
        "count": 1,
        "language": "en",
        "format": "json",
    }

    try:
        response = requests.get(GEOCODING_URL, params=params, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.Timeout:
        raise WeatherServiceError(
            "The location search timed out. Please check your internet connection and try again."
        )
    except requests.exceptions.ConnectionError:
        raise WeatherServiceError(
            "Could not connect to the Open-Meteo Geocoding service. Please check your internet connection."
        )
    except requests.exceptions.HTTPError:
        raise WeatherServiceError(
            "The Open-Meteo Geocoding service returned an error. Please try again shortly."
        )
    except (requests.exceptions.RequestException, ValueError):
        raise WeatherServiceError(
            "Unable to read location data from Open-Meteo right now. Please try again."
        )

    results = data.get("results")
    if not results:
        raise WeatherServiceError(
            f'City "{city_name}" could not be found. Please check the spelling or try a nearby major city.'
        )

    top_match = results[0]
    latitude = top_match.get("latitude")
    longitude = top_match.get("longitude")
    if latitude is None or longitude is None:
        raise WeatherServiceError(
            f'Location coordinates were unavailable for "{city_name}". Please try another city.'
        )

    return {
        "name": top_match.get("name", city_name),
        "admin1": top_match.get("admin1", ""),
        "country": top_match.get("country", "Unknown"),
        "latitude": latitude,
        "longitude": longitude,
    }


def get_weather_data(latitude, longitude):
    """
    Fetch current weather, hourly forecast, and 7-day daily forecast
    from the Open-Meteo Weather Forecast API using metric (Celsius) units.
    """
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,relative_humidity_2m,apparent_temperature,"
            "is_day,precipitation,weather_code,wind_speed_10m"
        ),
        "hourly": "temperature_2m,precipitation_probability,weather_code,is_day",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min",
        "temperature_unit": "celsius",
        "wind_speed_unit": "kmh",
        "precipitation_unit": "mm",
        "timezone": "auto",
        "forecast_days": 7,
    }

    try:
        response = requests.get(FORECAST_URL, params=params, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.Timeout:
        raise WeatherServiceError(
            "The weather forecast request timed out. Please try again."
        )
    except requests.exceptions.ConnectionError:
        raise WeatherServiceError(
            "Could not connect to the Open-Meteo Weather service. Please check your internet connection."
        )
    except requests.exceptions.HTTPError:
        raise WeatherServiceError(
            "The Open-Meteo Weather service returned an error. Please try again shortly."
        )
    except (requests.exceptions.RequestException, ValueError):
        raise WeatherServiceError(
            "Unable to read weather forecast data from Open-Meteo right now. Please try again."
        )

    # Verify the expected sections exist before trying to render them
    if not all(key in data for key in ("current", "hourly", "daily")):
        raise WeatherServiceError(
            "Incomplete weather data was received from Open-Meteo. Please try again."
        )

    return data


def format_local_datetime(iso_time):
    """Format an ISO timestamp (e.g. '2026-12-30T21:15') into a readable string."""
    dt = datetime.fromisoformat(iso_time)
    hour_12 = dt.strftime("%I").lstrip("0") or "12"
    am_pm = dt.strftime("%p")
    return f"{dt.strftime('%A')}, {dt.day} {dt.strftime('%b %Y')} • {hour_12}:{dt.strftime('%M')} {am_pm}"


def format_hour_label(iso_time):
    """Format an hourly ISO timestamp (e.g. '2026-12-30T22:00') into '10 PM'."""
    dt = datetime.fromisoformat(iso_time)
    hour_12 = dt.strftime("%I").lstrip("0") or "12"
    return f"{hour_12} {dt.strftime('%p')}"


def format_number(value, decimals=1):
    """Safely round numeric API values while keeping missing fields explicit."""
    if value is None:
        return "N/A"
    if decimals == 0:
        return round(value)
    return round(float(value), decimals)


def build_weather_view(location, raw_data):
    """
    Transform raw Open-Meteo JSON into a clean dictionary tailored for Jinja2.
    """
    current_raw = raw_data["current"]
    hourly_raw = raw_data["hourly"]
    daily_raw = raw_data["daily"]

    current_time_str = current_raw.get("time", "")
    is_day = bool(current_raw.get("is_day", 1))
    current_condition = describe_weather_code(current_raw.get("weather_code"), is_day=is_day)

    current_info = {
        "temperature": format_number(current_raw.get("temperature_2m"), 0),
        "feels_like": format_number(current_raw.get("apparent_temperature"), 0),
        "humidity": format_number(current_raw.get("relative_humidity_2m"), 0),
        "wind_speed": format_number(current_raw.get("wind_speed_10m"), 1),
        "precipitation": format_number(current_raw.get("precipitation"), 1),
        "condition": current_condition["label"],
        "icon": current_condition["icon"],
        "theme": current_condition["theme"],
        "is_day": is_day,
        "local_time": format_local_datetime(current_time_str) if current_time_str else "Unavailable",
        "timezone": raw_data.get("timezone_abbreviation", ""),
    }

    # --- Hourly Forecast (next 24 hours from the city's current local hour) ---
    hourly_times = hourly_raw.get("time", [])
    hourly_temps = hourly_raw.get("temperature_2m", [])
    hourly_precip = hourly_raw.get("precipitation_probability", [])
    hourly_codes = hourly_raw.get("weather_code", [])
    hourly_is_day = hourly_raw.get("is_day", [])

    start_index = 0
    if current_time_str and hourly_times:
        current_hour_prefix = current_time_str[:13]  # 'YYYY-MM-DDTHH'
        for idx, t in enumerate(hourly_times):
            if t[:13] >= current_hour_prefix:
                start_index = idx
                break

    hourly_forecast = []
    for idx in range(start_index, min(start_index + 24, len(hourly_times))):
        code = hourly_codes[idx] if idx < len(hourly_codes) else None
        day_flag = bool(hourly_is_day[idx]) if idx < len(hourly_is_day) else True
        cond = describe_weather_code(code, is_day=day_flag)
        precip_prob = hourly_precip[idx] if idx < len(hourly_precip) and hourly_precip[idx] is not None else 0
        temp_val = hourly_temps[idx] if idx < len(hourly_temps) else None

        hourly_forecast.append(
            {
                "time": "Now" if idx == start_index else format_hour_label(hourly_times[idx]),
                "temperature": format_number(temp_val, 0),
                "precip_prob": int(round(precip_prob)),
                "condition": cond["label"],
                "icon": cond["icon"],
                "is_now": idx == start_index,
            }
        )

    # --- 7-Day Daily Forecast ---
    daily_times = daily_raw.get("time", [])
    daily_codes = daily_raw.get("weather_code", [])
    daily_max = daily_raw.get("temperature_2m_max", [])
    daily_min = daily_raw.get("temperature_2m_min", [])

    valid_mins = [t for t in daily_min if t is not None]
    valid_maxs = [t for t in daily_max if t is not None]
    week_min = min(valid_mins) if valid_mins else 0
    week_max = max(valid_maxs) if valid_maxs else 1
    week_span = max(week_max - week_min, 1)

    daily_forecast = []
    for idx, date_str in enumerate(daily_times):
        dt = datetime.fromisoformat(date_str)
        code = daily_codes[idx] if idx < len(daily_codes) else None
        cond = describe_weather_code(code, is_day=True)
        low = daily_min[idx] if idx < len(daily_min) else None
        high = daily_max[idx] if idx < len(daily_max) else None

        if low is not None and high is not None:
            bar_left = round(((low - week_min) / week_span) * 100, 1)
            bar_width = round(max(((high - low) / week_span) * 100, 8), 1)
        else:
            bar_left = 0
            bar_width = 0

        daily_forecast.append(
            {
                "day": "Today" if idx == 0 else dt.strftime("%a"),
                "date": f"{dt.day} {dt.strftime('%b')}",
                "condition": cond["label"],
                "icon": cond["icon"],
                "temp_max": format_number(high, 0),
                "temp_min": format_number(low, 0),
                "bar_left": bar_left,
                "bar_width": bar_width,
            }
        )

    # Display city, optional state/region (if different from city name), and country
    region = location["admin1"]
    display_region = region if region and region.lower() != location["name"].lower() else ""

    return {
        "location": {
            "name": location["name"],
            "region": display_region,
            "country": location["country"],
            "latitude": round(location["latitude"], 2),
            "longitude": round(location["longitude"], 2),
        },
        "current": current_info,
        "hourly": hourly_forecast,
        "daily": daily_forecast,
    }


@app.route("/", methods=["GET"])
def index():
    """
    Main dashboard route.
    - No 'city' query parameter: shows a clean welcome/search screen.
    - Empty 'city' query parameter: prompts the user to enter a city name.
    - Valid 'city': fetches live Open-Meteo data and renders the dashboard.
    """
    weather = None
    error = None
    city_query = ""
    theme = "default"

    if "city" in request.args:
        city_query = request.args.get("city", "").strip()
        if not city_query:
            error = "Please enter a city name to search."
        else:
            try:
                location = get_coordinates(city_query)
                raw_weather = get_weather_data(location["latitude"], location["longitude"])
                weather = build_weather_view(location, raw_weather)
                theme = weather["current"]["theme"]
            except WeatherServiceError as exc:
                error = str(exc)

    return render_template(
        "index.html",
        weather=weather,
        error=error,
        city_query=city_query,
        theme=theme,
        suggested_cities=SUGGESTED_CITIES,
    )


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
