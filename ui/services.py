# ui/services.py
from weather.services import get_weather
from astro.services import get_astral_data
from scoring.logic import compute_scores, FactorInput

def compute_score_bundle(lat: float, lon: float, d: str, activity: str = "day"):
    w = get_weather(lat, lon, d)
    a = get_astral_data(lat, lon, d)
    out = compute_scores(
        FactorInput(
            cloud=w.cloud, precip_prob=w.precip, wind_kmh=w.wind,
            temp_c=w.temp, moon_frac=a.moon_frac, hours_ratio=a.hours_ratio(activity),
        ),
        prefers_dark_nights=(activity == "night"),
    )
    return out
