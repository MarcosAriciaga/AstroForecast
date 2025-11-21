# ui/views.py
from datetime import date
from calendar import monthrange
from django.shortcuts import render

from weather.services import get_weather
from astro.services import get_astral_data
from scoring.logic import compute_scores, FactorInput


def _compute_score(lat: float, lon: float, d: str, activity: str = "day"):
    """Orquesta los servicios y devuelve el objeto de puntaje."""
    w = get_weather(lat, lon, d)
    a = get_astral_data(lat, lon, d)
    out = compute_scores(
        FactorInput(
            cloud=w.cloud,
            precip_prob=w.precip,
            wind_kmh=w.wind,
            temp_c=w.temp,
            moon_frac=a.moon_frac,
            hours_ratio=a.hours_ratio(activity),
        ),
        prefers_dark_nights=(activity == "night"),
    )
    return out


def home_view(request):
    """Página principal: puntaje del día seleccionado."""
    lat = float(request.GET.get("lat", 19.4326))
    lon = float(request.GET.get("lon", -99.1332))
    d = request.GET.get("date", str(date.today()))
    activity = request.GET.get("activity", "day")

    out = _compute_score(lat, lon, d, activity)
    ctx = {
        "lat": lat,
        "lon": lon,
        "date": d,
        "activity": activity,
        "scores": {
            "cloud": out.cloud,
            "rain": out.rain,
            "wind": out.wind,
            "temp": out.temp,
            "moon": out.moon,
            "hours": out.hours,
        },
        "final": out.final,
        "label": out.label,
        "dominant": out.dominant,
    }
    return render(request, "ui/home.html", ctx)


def calendar_view(request):
    """Calendario mensual con puntaje por día."""
    lat = float(request.GET.get("lat", 19.4326))
    lon = float(request.GET.get("lon", -99.1332))
    month = request.GET.get("month") or date.today().strftime("%Y-%m")
    activity = request.GET.get("activity", "day")

    y, m = map(int, month.split("-"))
    days_in_month = monthrange(y, m)[1]

    days = []
    for day in range(1, days_in_month + 1):
        ds = date(y, m, day).isoformat()
        try:
            out = _compute_score(lat, lon, ds, activity)
            days.append({"date": ds, "final": out.final, "label": out.label})
        except Exception as e:
            days.append({"date": ds, "error": str(e)})

    ctx = {"lat": lat, "lon": lon, "month": month, "activity": activity, "days": days}
    return render(request, "ui/calendar.html", ctx)
