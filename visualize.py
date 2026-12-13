"""Draw the airport network and highlight chosen routes."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

COLORS = ["#d62728", "#1f77b4", "#2ca02c", "#ff7f0e"]


def plot_routes(planner, routes, path, title):
    fig, ax = plt.subplots(figsize=(13, 6.5))
    for a, flights in planner.graph.items():
        for f in flights:
            if a < f["dest"]:
                p, q = planner.airports[a], planner.airports[f["dest"]]
                ax.plot([p["lon"], q["lon"]], [p["lat"], q["lat"]], color="#cccccc", lw=0.6, zorder=1)
    for code, a in planner.airports.items():
        ax.scatter(a["lon"], a["lat"], s=18, color="#444444", zorder=3)
        ax.annotate(code, (a["lon"], a["lat"]), fontsize=7, xytext=(3, 3), textcoords="offset points")
    for i, r in enumerate(routes):
        pts = [planner.airports[c] for c in r["path"]]
        ax.plot([p["lon"] for p in pts], [p["lat"] for p in pts], color=COLORS[i % 4], lw=2.4,
                zorder=2, label=f"Option {i + 1}: {' > '.join(r['path'])}  (${r['price']:.0f})")
    ax.set_title(title, fontweight="bold")
    ax.set_xlabel("Longitude"); ax.set_ylabel("Latitude")
    ax.legend(loc="lower left", fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout(); plt.savefig(path, dpi=150); plt.close()
