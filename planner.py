"""
Flight route planner: graph search over an airport network.

* best_route  - Dijkstra's algorithm on (airport, flights_taken) states, so a
                limit on the number of stops is respected.
* top_routes  - exhaustive search of all simple routes within the stop limit,
                sorted by the chosen criterion (used for alternatives).
Criteria: price (USD), duration (minutes, includes layovers), distance (km).
"""
import csv
import difflib
import heapq
from collections import defaultdict

CRITERIA = ("price", "duration", "distance")


class PlannerError(Exception):
    """Raised for invalid input (shown to the user)."""


class FlightPlanner:
    def __init__(self, airports_csv="data/airports.csv", routes_csv="data/routes.csv",
                 layover_min=90):
        self.layover_min = layover_min
        self.airports, self.graph = {}, defaultdict(list)
        with open(airports_csv, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                r["lat"], r["lon"] = float(r["lat"]), float(r["lon"])
                self.airports[r["code"]] = r
        with open(routes_csv, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                self.graph[r["origin"]].append({
                    "origin": r["origin"], "dest": r["destination"],
                    "distance": float(r["distance_km"]),
                    "duration": float(r["duration_min"]),
                    "price": float(r["price_usd"])})

    # ---------------------------------------------------------- helpers
    def check(self, code):
        code = code.strip().upper()
        if code not in self.airports:
            close = difflib.get_close_matches(code, self.airports, n=3)
            hint = f" Did you mean {', '.join(close)}?" if close else ""
            raise PlannerError(f"Unknown airport '{code}'.{hint}")
        return code

    def _validate(self, src, dst, criterion, avoid):
        src, dst = self.check(src), self.check(dst)
        avoid = {self.check(a) for a in avoid}
        if src == dst:
            raise PlannerError("Origin and destination are the same.")
        if criterion not in CRITERIA:
            raise PlannerError(f"Criterion must be one of {CRITERIA}.")
        if src in avoid or dst in avoid:
            raise PlannerError("You cannot avoid the origin or destination airport.")
        return src, dst, avoid

    def _weight(self, flight, criterion, is_connection):
        if criterion == "duration":
            return flight["duration"] + (self.layover_min if is_connection else 0)
        return flight[criterion]

    def _summarise(self, path):
        legs = [next(f for f in self.graph[a] if f["dest"] == b) for a, b in zip(path, path[1:])]
        layovers = self.layover_min * (len(legs) - 1)
        return {"path": list(path), "legs": legs, "stops": len(legs) - 1,
                "price": sum(l["price"] for l in legs),
                "distance": sum(l["distance"] for l in legs),
                "flight_min": sum(l["duration"] for l in legs),
                "layover_min": layovers,
                "duration": sum(l["duration"] for l in legs) + layovers}

    # ------------------------------------------------------- algorithms
    def best_route(self, src, dst, criterion="price", max_stops=2, avoid=()):
        src, dst, avoid = self._validate(src, dst, criterion, avoid)
        heap, seen = [(0.0, 0, src, (src,))], set()      # cost, flights taken, node, path
        while heap:
            cost, taken, node, path = heapq.heappop(heap)
            if node == dst:
                return self._summarise(path)
            if (node, taken) in seen or taken > max_stops:
                continue
            seen.add((node, taken))
            for f in self.graph[node]:
                nxt = f["dest"]
                if nxt in avoid or nxt in path:
                    continue
                w = self._weight(f, criterion, taken > 0)
                heapq.heappush(heap, (cost + w, taken + 1, nxt, path + (nxt,)))
        return None

    def all_routes(self, src, dst, max_stops=2, avoid=()):
        src, dst, avoid = self._validate(src, dst, "price", avoid)
        found = []

        def dfs(node, path):
            if node == dst:
                found.append(self._summarise(path))
                return
            if len(path) - 1 > max_stops:          # flights taken so far > allowed
                return
            for f in self.graph[node]:
                if f["dest"] not in path and f["dest"] not in avoid:
                    dfs(f["dest"], path + [f["dest"]])

        dfs(src, [src])
        return found

    def top_routes(self, src, dst, criterion="price", max_stops=2, avoid=(), k=3):
        if criterion not in CRITERIA:
            raise PlannerError(f"Criterion must be one of {CRITERIA}.")
        routes = self.all_routes(src, dst, max_stops, avoid)
        return sorted(routes, key=lambda r: (r[criterion], r["stops"]))[:k]

    def compare(self, src, dst, max_stops=2, avoid=()):
        """Best route for each criterion, side by side."""
        return {c: self.best_route(src, dst, c, max_stops, avoid) for c in CRITERIA}
