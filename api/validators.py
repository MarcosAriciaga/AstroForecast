from datetime import date

def parse_query(qp):
    lat = float(qp.get("lat"))
    lon = float(qp.get("lon"))
    d = qp.get("date") or str(date.today())
    activity = qp.get("activity", "day")
    month = qp.get("month")
    return lat, lon, d, activity, month
