import scrapy
from datetime import datetime, timedelta, timezone

# 10+ точек по Казахстану (можете добавить ещё)
LOCATIONS = [
    ("Astana", 51.1694, 71.4491),
    ("Almaty", 43.2389, 76.8897),
    ("Shymkent", 42.3155, 69.5869),
    ("Karaganda", 49.8064, 73.0855),
    ("Pavlodar", 52.2873, 76.9674),
    ("Aktobe", 50.2839, 57.1660),
    ("Atyrau", 47.0945, 51.9236),
    ("Kostanay", 53.2144, 63.6246),
    ("Ust-Kamenogorsk", 49.9483, 82.6285),
    ("Semey", 50.4111, 80.2275),
    ("Kyzylorda", 44.8528, 65.5092),
    ("Taldykorgan", 45.0156, 78.3739),
]

# сколько дней назад брать (30 дней => гарантированно 1000+ строк)
DAYS_BACK = 30

class KZWeatherHourlySpider(scrapy.Spider):
    name = "kz_weather_hourly"
    custom_settings = {
        "ROBOTSTXT_OBEY": False,
        "DOWNLOAD_DELAY": 0.2,
        "AUTOTHROTTLE_ENABLED": True,
        "USER_AGENT": "Mozilla/5.0 (compatible; FireSignalKZ-ResearchBot/1.0)"
    }

    def start_requests(self):
        # У Historical API есть задержка, поэтому берём диапазон до (today - 3 дня) на всякий случай
        end_date = (datetime.now(timezone.utc) - timedelta(days=3)).date()
        start_date = (end_date - timedelta(days=DAYS_BACK)).isoformat()
        end_date = end_date.isoformat()

        for city, lat, lon in LOCATIONS:
            url = (
                "https://archive-api.open-meteo.com/v1/archive"
                f"?latitude={lat}&longitude={lon}"
                f"&start_date={start_date}&end_date={end_date}"
                "&hourly=temperature_2m,relative_humidity_2m,precipitation,weather_code,wind_speed_10m"
                "&timezone=UTC"
            )
            yield scrapy.Request(url, callback=self.parse, meta={"city": city, "lat": lat, "lon": lon})

    def parse(self, response):
        data = response.json()
        city = response.meta["city"]
        lat = response.meta["lat"]
        lon = response.meta["lon"]
        now = datetime.now(timezone.utc).isoformat()

        hourly = data.get("hourly", {})
        times = hourly.get("time", [])
        temp = hourly.get("temperature_2m", [])
        hum = hourly.get("relative_humidity_2m", [])
        prc = hourly.get("precipitation", [])
        code = hourly.get("weather_code", [])
        wind = hourly.get("wind_speed_10m", [])

        # склеиваем построчно
        for i in range(len(times)):
            yield {
                "city": city,
                "latitude": lat,
                "longitude": lon,
                "time": times[i],
                "temperature_2m": temp[i] if i < len(temp) else None,
                "relative_humidity_2m": hum[i] if i < len(hum) else None,
                "wind_speed_10m": wind[i] if i < len(wind) else None,
                "precipitation": prc[i] if i < len(prc) else None,
                "weather_code": code[i] if i < len(code) else None,
                "source": "open-meteo",
                "scraped_at": now,
            }
