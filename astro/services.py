# astro/services.py
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Tuple
from math import isfinite

from astral import LocationInfo, moon
from astral.sun import sun

# Utilidad: clamp
def _clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))

def _parse_date(d) -> datetime:
    # Acepta "YYYY-MM-DD" o datetime/date; retorna datetime en UTC (00:00)
    if isinstance(d, datetime):
        return d.replace(tzinfo=timezone.utc)
    try:
        dt = datetime.fromisoformat(str(d))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except Exception:
        return datetime.now(timezone.utc)

def _sun_times(lat: float, lon: float, d) -> Tuple[datetime, datetime, datetime, datetime]:
    """Retorna (dawn, sunrise, sunset, dusk) en UTC para la fecha/coords."""
    dt = _parse_date(d).date()
    loc = LocationInfo(name="loc", region="-", timezone="UTC", latitude=lat, longitude=lon)
    s = sun(loc.observer, date=dt, tzinfo=timezone.utc)
    return s["dawn"], s["sunrise"], s["sunset"], s["dusk"]

def _hours(td) -> float:
    return max(0.0, td.total_seconds() / 3600.0)

@dataclass
class AstroData:
    moon_frac: float           # 0..1
    daylight_hours: float      # horas de luz del día
    night_hours: float         # horas de oscuridad útil del mismo día

    def hours_ratio(self, activity: str = "day") -> float:
        """
        Normaliza horas útiles a [0..1].
          - activity='day'  : ratio = daylight_hours / 12h
          - activity='night': ratio = night_hours    / 10h
        Ajusta los targets si lo deseas.
        """
        if activity == "night":
            target = 10.0
            return _clamp(self.night_hours / target)
        target = 12.0
        return _clamp(self.daylight_hours / target)

def get_astral_data(lat: float, lon: float, the_date) -> AstroData:
    """
    Calcula:
      - fracción iluminada de la luna (aprox 0..1)
      - horas de luz (sunrise→sunset)
      - horas de noche útil = 24h - daylight
    """
    # Fracción de luna ~ fase/29.53
    try:
        dt = _parse_date(the_date)
        frac = moon.phase(dt) / 29.53
    except Exception:
        frac = 0.0

    # Horas luz/noche
    try:
        dawn, sunrise, sunset, dusk = _sun_times(lat, lon, the_date)
        daylight = _hours(sunset - sunrise)
        night = max(0.0, 24.0 - daylight)
        if not (isfinite(daylight) and isfinite(night)):
            daylight, night = 12.0, 12.0
    except Exception:
        daylight, night = 12.0, 12.0

    return AstroData(
        moon_frac=_clamp(frac),
        daylight_hours=daylight,
        night_hours=night,
    )
