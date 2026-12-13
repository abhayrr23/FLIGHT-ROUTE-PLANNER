"""
Network analysis: which airports are hubs, and how expensive is it to reach
every airport from one origin?   Run: python analysis.py [ORIGIN]   (default DEL)
"""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from planner import FlightPlanner

planner = FlightPlanner()
origin = (sys.argv[1] if len(sys.argv) > 1 else "DEL").upper()

# 1. Hubs = airports with the most direct routes
degree = sorted(((len(v), k) for k, v in planner.graph.items()), reverse=True)
print("Top hubs (direct routes):", ", ".join(f"{c} ({n})" for n, c in degree[:6]))

# 2. Cheapest fare and number of stops to every other airport
rows = []
for code in planner.airports:
    if code == origin:
        continue
    r = planner.best_route(origin, code, "price", max_stops=3)
    if r:
        rows.append((code, r["price"], r["stops"]))
rows.sort(key=lambda x: x[1])
print(f"\nCheapest fare from {origin}:")
for code, price, stops in rows:
    print(f"  {code}: ${price:.0f}  ({stops} stop{'s' if stops != 1 else ''})")

fig, ax = plt.subplots(1, 2, figsize=(13, 5))
ax[0].barh([c for n, c in degree[:10]][::-1], [n for n, c in degree[:10]][::-1], color="#1f77b4")
ax[0].set_title("Top 10 hubs by number of direct routes")
palette = {0: "#2ca02c", 1: "#ff7f0e", 2: "#d62728", 3: "#7f7f7f"}
ax[1].barh([r[0] for r in rows][::-1], [r[1] for r in rows][::-1],
           color=[palette[r[2]] for r in rows][::-1])
ax[1].set_title(f"Cheapest fare from {origin} (green=direct, orange=1 stop, red=2 stops)")
ax[1].set_xlabel("Price (USD, illustrative)")
for a in ax:
    a.spines[["top", "right"]].set_visible(False)
plt.tight_layout(); plt.savefig("images/network_analysis.png", dpi=150)
print("\nChart saved to images/network_analysis.png")
