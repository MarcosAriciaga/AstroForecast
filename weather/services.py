import requests

BASE = "https://api.open-meteo.com/v1/forecast"
TIMEOUT = 10

class Weather:
    def __init__(self, cloud, precip, wind, temp):
        self.cloud = cloud      # 0..1
        self.precip = precip    # 0..1
        self.wind = wind        # km/h
        self.temp = temp        # °C

def get_weather(lat: float, lon: float, the_date: str) -> Weather:
    """
    Obtiene promedios horarios del día: nubosidad, prob. precip, viento, temp.
    """
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "cloudcover,precipitation_probability,windspeed_10m,temperature_2m",
        "timezone": "auto",
        "start_date": the_date,
        "end_date": the_date,
    }
    r = requests.get(BASE, params=params, timeout=TIMEOUT)
    r.raise_for_status()
    hourly = r.json().get("hourly", {})

    def avg(key: str):
        vals = hourly.get(key, [])
        if not vals:
            return 0.0
        v = sum(vals) / len(vals)
        # escala 0..100 => 0..1 solo para %; temp y viento se quedan igual
        return v/100 if key not in ("temperature_2m", "windspeed_10m") else v

    return Weather(
        cloud=avg("cloudcover"),
        precip=avg("precipitation_probability"),
        wind=avg("windspeed_10m"),
        temp=avg("temperature_2m"),
    )
