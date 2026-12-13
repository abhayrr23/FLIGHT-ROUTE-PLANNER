"""
Flight Route Planner - command line.

  python main.py DEL MEX                         # cheapest route (max 2 stops)
  python main.py DEL MEX --by duration           # fastest route
  python main.py DEL MEX --top 3 --map           # 3 best options + map image
  python main.py DEL MEX --avoid DXB --max-stops 3
  python main.py DEL MEX --compare               # cheapest vs fastest vs shortest
  python main.py --list                          # show all airports
"""
import argparse
import os
from planner import FlightPlanner, PlannerError
from visualize import plot_routes


def hm(minutes):
    return f"{int(minutes // 60)}h {int(minutes % 60):02d}m"


def show(planner, r, title):
    print(f"\n{title}: {' -> '.join(r['path'])}")
    for l in r["legs"]:
        print(f"   {l['origin']} -> {l['dest']}   {l['distance']:>6,.0f} km   {hm(l['duration']):>7}   ${l['price']:.0f}")
    lay = f" (incl. {r['stops']} layover{'s' if r['stops'] != 1 else ''} of {planner.layover_min} min)" if r["stops"] else ""
    print(f"   TOTAL: ${r['price']:.0f} | {r['distance']:,.0f} km | {hm(r['duration'])}{lay}")


ap = argparse.ArgumentParser()
ap.add_argument("origin", nargs="?")
ap.add_argument("destination", nargs="?")
ap.add_argument("--by", default="price", choices=["price", "duration", "distance"])
ap.add_argument("--max-stops", type=int, default=2)
ap.add_argument("--avoid", nargs="*", default=[])
ap.add_argument("--top", type=int, default=1)
ap.add_argument("--compare", action="store_true")
ap.add_argument("--map", action="store_true")
ap.add_argument("--list", action="store_true")
args = ap.parse_args()

try:
    planner = FlightPlanner()
    if args.list:
        for code, a in sorted(planner.airports.items()):
            print(f"{code}  {a['city']}, {a['country']}  ({a['name']})")
        raise SystemExit
    if not (args.origin and args.destination):
        ap.error("give an origin and a destination, e.g. DEL MEX (or use --list)")

    if args.compare:
        shown = planner.compare(args.origin, args.destination, args.max_stops, args.avoid)
        routes = [r for r in shown.values() if r]
        for crit, r in shown.items():
            show(planner, r, f"Best by {crit}") if r else print(f"\nNo route by {crit}.")
    else:
        routes = planner.top_routes(args.origin, args.destination, args.by,
                                    args.max_stops, args.avoid, args.top)
        if not routes:
            raise SystemExit(f"No route found within {args.max_stops} stops. Try --max-stops {args.max_stops + 1}.")
        for i, r in enumerate(routes, 1):
            show(planner, r, f"Option {i} (by {args.by})")

    if args.map and routes:
        os.makedirs("images", exist_ok=True)
        out = f"images/route_{routes[0]['path'][0]}_{routes[0]['path'][-1]}.png"
        plot_routes(planner, routes, out, f"{routes[0]['path'][0]} to {routes[0]['path'][-1]}")
        print(f"\nMap saved to {out}")
except PlannerError as e:
    raise SystemExit(f"Error: {e}")
