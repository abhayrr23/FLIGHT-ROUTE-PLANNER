"""
Generates data/airports.csv and data/routes.csv.
Distances are real great-circle distances. Prices and durations are ILLUSTRATIVE
(derived from distance with a seeded random variation) - not real airline fares.
Run:  python make_data.py
"""
import csv
import math
import random

AIRPORTS = [  # code, name, city, country, lat, lon
    ("DEL", "Indira Gandhi Intl", "Delhi", "India", 28.5562, 77.1000),
    ("BOM", "Chhatrapati Shivaji Maharaj Intl", "Mumbai", "India", 19.0896, 72.8656),
    ("BLR", "Kempegowda Intl", "Bengaluru", "India", 13.1986, 77.7066),
    ("MAA", "Chennai Intl", "Chennai", "India", 12.9941, 80.1709),
    ("CCU", "Netaji Subhas Chandra Bose Intl", "Kolkata", "India", 22.6547, 88.4467),
    ("HYD", "Rajiv Gandhi Intl", "Hyderabad", "India", 17.2403, 78.4294),
    ("IXC", "Chandigarh Intl", "Chandigarh", "India", 30.6735, 76.7885),
    ("ATQ", "Sri Guru Ram Dass Jee Intl", "Amritsar", "India", 31.7096, 74.7973),
    ("GOI", "Goa Intl", "Goa", "India", 15.3808, 73.8314),
    ("COK", "Cochin Intl", "Kochi", "India", 10.1520, 76.4019),
    ("DXB", "Dubai Intl", "Dubai", "UAE", 25.2532, 55.3657),
    ("DOH", "Hamad Intl", "Doha", "Qatar", 25.2731, 51.6081),
    ("LHR", "Heathrow", "London", "UK", 51.4700, -0.4543),
    ("FRA", "Frankfurt", "Frankfurt", "Germany", 50.0379, 8.5622),
    ("MAD", "Adolfo Suarez Madrid-Barajas", "Madrid", "Spain", 40.4983, -3.5676),
    ("SIN", "Changi", "Singapore", "Singapore", 1.3644, 103.9915),
    ("BKK", "Suvarnabhumi", "Bangkok", "Thailand", 13.6900, 100.7501),
    ("JFK", "John F. Kennedy Intl", "New York", "USA", 40.6413, -73.7781),
    ("SFO", "San Francisco Intl", "San Francisco", "USA", 37.6213, -122.3790),
    ("IAH", "George Bush Intercontinental", "Houston", "USA", 29.9902, -95.3368),
    ("MEX", "Benito Juarez Intl", "Mexico City", "Mexico", 19.4361, -99.0719),
]

PAIRS = """
DEL-BOM DEL-BLR DEL-MAA DEL-CCU DEL-HYD DEL-IXC DEL-ATQ DEL-GOI DEL-COK
BOM-BLR BOM-MAA BOM-CCU BOM-HYD BOM-GOI BOM-COK BOM-IXC BLR-MAA BLR-HYD
BLR-COK BLR-GOI MAA-HYD MAA-COK CCU-HYD CCU-BLR
DEL-DXB BOM-DXB COK-DXB BLR-DXB HYD-DXB MAA-DXB DEL-DOH BOM-DOH
DEL-LHR BOM-LHR DEL-FRA DEL-SIN BOM-SIN MAA-SIN BLR-SIN DEL-BKK CCU-BKK
DEL-JFK DEL-SFO BLR-SFO
DXB-LHR DXB-FRA DXB-MAD DOH-LHR DOH-FRA DOH-MAD DXB-JFK DOH-JFK
DXB-SIN DXB-BKK DOH-SIN DOH-BKK SIN-BKK SIN-SFO SIN-LHR
LHR-JFK FRA-JFK MAD-JFK LHR-SFO FRA-SFO MAD-MEX LHR-IAH FRA-IAH
JFK-MEX JFK-SFO JFK-IAH SFO-MEX SFO-IAH IAH-MEX
""".split()


def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi, dlmb = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlmb / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def main():
    rng = random.Random(7)
    info = {a[0]: a for a in AIRPORTS}
    with open("data/airports.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["code", "name", "city", "country", "lat", "lon"])
        w.writerows(AIRPORTS)
    rows = []
    for pair in PAIRS:
        a, b = pair.split("-")
        d = haversine_km(info[a][4], info[a][5], info[b][4], info[b][5])
        domestic = info[a][3] == info[b][3]
        base = (35 + 0.06 * d) if domestic else (80 + 0.07 * d)
        price = round(base * rng.uniform(0.85, 1.2))
        minutes = round(d / 830 * 60 + 35)          # cruise 830 km/h + 35 min taxi/climb
        for o, t in ((a, b), (b, a)):               # flights run both ways
            rows.append([o, t, round(d), minutes, price])
    with open("data/routes.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["origin", "destination", "distance_km", "duration_min", "price_usd"])
        w.writerows(rows)
    print(f"{len(AIRPORTS)} airports, {len(rows)} directed flights written to data/")


if __name__ == "__main__":
    main()
