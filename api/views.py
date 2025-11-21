# api/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from datetime import date
from weather.services import get_weather
from astro.services import get_astral_data
from scoring.logic import compute_scores, FactorInput

class HealthView(APIView):
    def get(self, request):
        return Response({"status": "ok"})

class ScoreView(APIView):
    def get(self, request):
        try:
            lat = float(request.GET.get("lat", 19.4326))
            lon = float(request.GET.get("lon", -99.1332))
            d = request.GET.get("date", str(date.today()))
            activity = request.GET.get("activity", "day")
            w = get_weather(lat, lon, d)
            a = get_astral_data(lat, lon, d)
            inp = FactorInput(
                cloud=w.cloud, precip_prob=w.precip, wind_kmh=w.wind,
                temp_c=w.temp, moon_frac=a.moon_frac, hours_ratio=a.hours_ratio(activity),
            )
            out = compute_scores(inp, prefers_dark_nights=(activity == "night"))
            return Response({
                "location": {"lat": lat, "lon": lon},
                "date": d,
                "scores": {k: getattr(out, k) for k in ["cloud","rain","wind","temp","moon","hours"]},
                "final": out.final, "label": out.label, "dominant_factor": out.dominant,
                "meta": {"source": "open-meteo", "astral": "sun/moon"},
            })
        except Exception as e:
            return Response({"error": f"{e}"}, status=status.HTTP_502_BAD_GATEWAY)

class CalendarView(APIView):
    def get(self, request):
        # versión simple por ahora
        return Response({
            "month": request.GET.get("month","2025-11"),
            "location": {
                "lat": float(request.GET.get("lat", 19.4326)),
                "lon": float(request.GET.get("lon", -99.1332))
            },
            "days": []
        })
