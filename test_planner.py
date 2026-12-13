import unittest
from planner import FlightPlanner, PlannerError, CRITERIA

P = FlightPlanner()


class TestPlanner(unittest.TestCase):
    def test_dijkstra_matches_brute_force_for_every_pair(self):
        """Dijkstra must find the same optimum as checking every possible route."""
        codes = sorted(P.airports)
        for src in codes:
            for dst in codes:
                if src == dst:
                    continue
                every = P.all_routes(src, dst, max_stops=2)
                for crit in CRITERIA:
                    best = P.best_route(src, dst, crit, max_stops=2)
                    if not every:
                        self.assertIsNone(best)
                    else:
                        self.assertAlmostEqual(best[crit], min(r[crit] for r in every), places=6,
                                               msg=f"{src}-{dst} {crit}")

    def test_stop_limit_respected(self):
        for stops in (0, 1, 2):
            r = P.best_route("DEL", "MEX", "price", max_stops=stops)
            if r:
                self.assertLessEqual(r["stops"], stops)

    def test_direct_only_returns_none_when_no_direct_flight(self):
        self.assertIsNone(P.best_route("IXC", "MEX", "price", max_stops=0))

    def test_avoid_airport(self):
        r = P.best_route("DEL", "MEX", "price", max_stops=3, avoid=["DXB"])
        self.assertNotIn("DXB", r["path"])

    def test_top_routes_sorted_and_distinct(self):
        top = P.top_routes("DEL", "MEX", "price", max_stops=3, k=4)
        prices = [r["price"] for r in top]
        self.assertEqual(prices, sorted(prices))
        self.assertEqual(len({tuple(r["path"]) for r in top}), len(top))

    def test_duration_includes_layovers(self):
        r = P.best_route("DEL", "MEX", "duration", max_stops=2)
        self.assertEqual(r["duration"], r["flight_min"] + 90 * r["stops"])

    def test_errors(self):
        with self.assertRaises(PlannerError):
            P.best_route("DEL", "XXX")
        with self.assertRaises(PlannerError):
            P.best_route("DEL", "DEL")
        with self.assertRaises(PlannerError):
            P.best_route("DEL", "MEX", avoid=["MEX"])
        with self.assertRaises(PlannerError):
            P.best_route("DEL", "MEX", criterion="comfort")


if __name__ == "__main__":
    unittest.main()
