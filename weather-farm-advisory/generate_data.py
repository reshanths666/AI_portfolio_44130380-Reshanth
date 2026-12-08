import pandas as pd
import random
from datetime import date, timedelta

random.seed(7)

records = []
start_date = date(2025, 1, 1)

for i in range(200):
    current_date = start_date + timedelta(days=i)

    temp_min = round(random.uniform(18, 30), 1)
    temp_max = round(temp_min + random.uniform(5, 17), 1)

    rainfall = round(random.uniform(0, 80), 1)
    humidity = random.randint(35, 95)
    wind = round(random.uniform(3, 25), 1)

    records.append({
        "date": current_date,
        "location": "Hyderabad",
        "temp_max_c": temp_max,
        "temp_min_c": temp_min,
        "rain_mm": rainfall,
        "humidity_pct": humidity,
        "wind_kmph": wind
    })

df = pd.DataFrame(records)

df.to_csv("data/weather_daily.csv", index=False)

print("Success! Created 200 weather records.")