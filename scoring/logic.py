from dataclasses import dataclass

def clamp(x, lo=0, hi=100):
    return max(lo, min(hi, x))

@dataclass
class FactorInput:
    cloud: float       # 0..1
    precip_prob: float # 0..1
    wind_kmh: float
    temp_c: float
    moon_frac: float   # 0..1
    hours_ratio: float # 0..1

@dataclass
class ScoreOutput:
    cloud:int; rain:int; wind:int; temp:int; moon:int; hours:int
    final:int; label:str; dominant:str

WEIGHTS = dict(cloud=.30, rain=.25, wind=.10, temp=.15, moon=.15, hours=.05)

def compute_scores(inp: FactorInput, prefers_dark_nights=True) -> ScoreOutput:
    cloud = round(100*(1 - inp.cloud))
    rain  = round(100*(1 - inp.precip_prob))
    wind  = clamp(round(100 - max(inp.wind_kmh - 10, 0)*5))
    temp  = clamp(round(100 - min(abs(inp.temp_c - 22)*5, 100)))
    moon  = round(100*((1 - inp.moon_frac) if prefers_dark_nights else inp.moon_frac))
    hours = round(100*inp.hours_ratio)
    parts = dict(cloud=cloud, rain=rain, wind=wind, temp=temp, moon=moon, hours=hours)
    final = round(sum(parts[k]*WEIGHTS[k] for k in WEIGHTS))
    label = 'Excelente' if final >= 80 else ('Aceptable' if final >= 50 else 'Malo')
    dominant = max(parts, key=parts.get)
    return ScoreOutput(**parts, final=final, label=label, dominant=dominant)
