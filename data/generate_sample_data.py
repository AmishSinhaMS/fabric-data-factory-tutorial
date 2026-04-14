"""Generate NYC Taxi Green sample data for the Data Factory tutorial.

Run: python generate_sample_data.py
Output: nyc_taxi_green_jan2015.csv (5,000 rows)
"""
import csv
import os
import random
from datetime import datetime, timedelta

random.seed(42)
OUTPUT_FILE = os.path.join(os.path.dirname(__file__), "nyc_taxi_green_jan2015.csv")
NUM_ROWS = 5000

def generate():
    rows = []
    base = datetime(2015, 1, 1)

    for _ in range(NUM_ROWS):
        pickup = base + timedelta(
            days=random.randint(0, 30),
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59),
        )
        trip_mins = random.randint(2, 60)
        dropoff = pickup + timedelta(minutes=trip_mins)
        vendor = random.choice([1, 2])
        passengers = random.randint(1, 6)
        distance = round(random.uniform(0.5, 25.0), 2)
        fare = round(2.50 + distance * 2.5 + trip_mins * 0.35, 2)
        tip = round(fare * random.uniform(0, 0.3), 2) if random.random() > 0.3 else 0
        tolls = round(random.choice([0, 0, 0, 5.54, 10.50, 2.50]), 2)
        tax = round(fare * 0.08875, 2)
        surcharge = 0.50
        total = round(fare + tip + tolls + tax + surcharge, 2)
        store_fwd = random.choice(["Y", "N", "N", "N"])

        rows.append({
            "vendorID": vendor,
            "lpepPickupDatetime": pickup.strftime("%Y-%m-%d %H:%M:%S"),
            "lpepDropoffDatetime": dropoff.strftime("%Y-%m-%d %H:%M:%S"),
            "passengerCount": passengers,
            "tripDistance": distance,
            "puLocationId": random.randint(1, 265),
            "doLocationId": random.randint(1, 265),
            "pickupLongitude": round(-73.9 + random.uniform(-0.2, 0.2), 6),
            "pickupLatitude": round(40.7 + random.uniform(-0.1, 0.1), 6),
            "dropoffLongitude": round(-73.9 + random.uniform(-0.2, 0.2), 6),
            "dropoffLatitude": round(40.7 + random.uniform(-0.1, 0.1), 6),
            "storeAndFwdFlag": store_fwd,
            "rateCodeID": random.choice([1, 1, 1, 1, 2, 5]),
            "paymentType": random.choice([1, 1, 2, 2, 3]),
            "fareAmount": fare,
            "extra": random.choice([0, 0.5, 1.0]),
            "mtaTax": 0.50,
            "tipAmount": tip,
            "tollsAmount": tolls,
            "improvementSurcharge": surcharge,
            "totalAmount": total,
            "tripType": 1,
            "ehailFee": "",
        })

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"Generated {len(rows)} rows -> {OUTPUT_FILE}")
    print(f"File size: {os.path.getsize(OUTPUT_FILE):,} bytes")


if __name__ == "__main__":
    generate()
