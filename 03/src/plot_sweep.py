"""Draw one comparison sheet per polygon from the sweep CSV and original points."""

import argparse
import csv
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

import numpy as np
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator

from src.four_point import refine
from src.sweep import DEFAULT_OMEGAS, load_polygon

# Keep the sign and size of each tension identifiable across all panels.
COLORS = {
    -1/2: "#a53860", -1/4: "#dc602e", -1/16: "#b68a04", 0: "#364152",
    1/16: "#008579", 1/8: "#2671b8", 1/4: "#6246b4", 1/2: "#b14fbb",
}


def draw_comparison(points, series, output: Path):
    """Reconstruct only the displayed curves; take diagnostics from the CSV."""
    # Show the milestones on the full grid, or all tensions in a small custom run.
    selected = [w for w in COLORS if w in series]
    if len(series) <= len(COLORS):
        selected = sorted(series)
    elif not selected:
        selected = sorted(series)[::int(np.ceil(len(series) / len(COLORS)))]
    level = min(int(series[w][-1]["level"]) for w in selected)
    fig = Figure(figsize=(13, 8), layout="constrained")
    fig.suptitle(f"{output.stem.capitalize()}   /   Four-point subdivision at level {level}",
                 fontsize=16, weight="bold")
    top, bottom = fig.subfigures(2, 1, height_ratios=(1.65, 1))
    cols = min(4, len(selected))
    panels = top.subplots((len(selected) + cols - 1) // cols, cols, squeeze=False)
    common_panels = []
    for ax in panels.flat:
        ax.set_axis_off()
        ax.set_aspect("equal", adjustable="box")
    diagnostics = bottom.subplots(1, 3)
    columns = ("D", "E_to_next", "J")
    titles = ("Longest edge $D_k$", "Level change $E_k$", "Largest slope jump $J_k$")
    for ax, title in zip(diagnostics, titles):
        ax.set(title=title, xlabel="Level k")
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        ax.grid(alpha=0.22)
        ax.spines[["right", "top"]].set_visible(False)

    for i, (panel, w) in enumerate(zip(panels.flat, selected)):
        color = COLORS.get(w, f"C{i}")
        refined = points
        for _ in range(level):
            refined = refine(refined, w, boundary="periodic")
        # At the extreme tensions many segments cross; keep the control polygon visible.
        extreme = abs(w) == 0.5
        line, = panel.plot(*np.vstack((refined, refined[0])).T, color=color,
                           lw=0.35 if extreme else 1.3, alpha=0.45 if extreme else 1)
        line.get_path().should_simplify = False
        if w != 0:
            panel.plot(*np.vstack((points, points[0])).T, "--", color="#8b96a3", lw=0.9)
        panel.scatter(*points.T, color="#263446", s=11, zorder=3)
        label = str(Fraction(w)) if w in COLORS else f"{w:g}"
        # The positive half-tension case extends far beyond the other curves.
        if w == 0.5:
            label += "  (own scale)"
        else:
            common_panels.append(panel)
        panel.set_title(f"ω = {label}", color=color, weight="bold")
        for ax, column in zip(diagnostics, columns):
            rows = [r for r in series[w] if r[column]]  # E is blank at the final level
            if rows:
                ax.plot([int(r["level"]) for r in rows], [float(r[column]) for r in rows],
                        ".-", color=color, lw=1.4)

    if common_panels:
        bounds = np.vstack([panel.dataLim.get_points() for panel in common_panels])
        pad = 0.05 * np.ptp(bounds, axis=0)
        limits = np.stack((bounds.min(axis=0) - pad, bounds.max(axis=0) + pad))
        for panel in common_panels:
            panel.set(xlim=limits[:, 0], ylim=limits[:, 1])

    for ax in diagnostics:
        if any(np.any(line.get_ydata() > 0) for line in ax.lines):
            ax.set_yscale("log", nonpositive="mask")
    bottom.supxlabel("Colors match the curves above. Zero values are omitted on log scales.",
                     fontsize=10, color="#495568")
    fig.savefig(output, dpi=160)


def draw_overview(groups, output: Path):
    """Compare the three inputs at the end of the ten-step experiment."""
    fig = Figure(figsize=(11, 8), layout="constrained")
    axes = fig.subplots(3, 1, sharex=True)
    fig.suptitle("Four-point subdivision   /   43 tensions after 10 refinements",
                 fontsize=16, weight="bold")
    styles = {"hexagon": ("#007e77", "o"), "asymmetric": ("#6747b4", "s"),
              "staircase": ("#bd501c", "^")}
    for name, series in groups.items():
        color, marker = styles[name]
        values = []
        for w, rows in sorted(series.items()):
            d0, j0 = float(rows[0]["D"]), float(rows[0]["J"])
            values.append((w, float(rows[10]["D"]) / d0,
                           float(rows[9]["E_to_next"]) / d0, float(rows[10]["J"]) / j0))
        omega, *metrics = np.array(values).T
        for ax, metric in zip(axes, metrics):
            # Do not interpolate over the large unsampled gaps next to ±1/2.
            ax.plot(omega[1:-1], np.where(metric[1:-1] > 0, metric[1:-1], np.nan),
                    color=color, lw=1.3, alpha=0.8)
            ax.scatter(omega, metric, marker=marker, color=color, s=23, linewidths=0.4,
                       edgecolors="white", label=name.capitalize(), zorder=3)
    for ax, label in zip(axes, ("Longest edge\n$D_{10}/D_0$", "Last change\n$E_9/D_0$",
                                "Slope jump\n$J_{10}/J_0$")):
        ax.set_yscale("log", nonpositive="mask")
        ax.set_ylabel(label)
        ax.grid(alpha=0.23)
        ax.spines[["right", "top"]].set_visible(False)
        ax.axvline(1 / 16, color="#44546b", ls=":", lw=1.2)
    axes[0].legend(loc="upper center", ncol=3, frameon=False)
    axes[1].text(0, 0.76, "$E_9=0$ at ω = 0", transform=axes[1].get_xaxis_transform(),
                 ha="center", fontsize=9, backgroundcolor="white")
    axes[2].axhline(1, color="#44546b", ls="--", lw=1)
    ticks = [-1/2, -5/16, -1/4, -1/8, 0, 1/16, 1/8, 1/4, 5/16, 1/2]
    axes[2].set_xticks(ticks, [str(Fraction(w)) for w in ticks])
    axes[2].set_xlabel("Tension ω")
    fig.savefig(output, dpi=160)


def plot_sweep(metrics: Path, data_dir: Path):
    groups = defaultdict(lambda: defaultdict(list))
    with metrics.open(newline="") as file:
        for row in csv.DictReader(file):
            groups[row["polygon"]][float(row["omega"])].append(row)
    for polygon, series in groups.items():
        points = load_polygon(data_dir / f"{polygon}.csv")
        draw_comparison(points, series, metrics.with_name(f"{polygon}.png"))
    if (set(groups) == {"hexagon", "asymmetric", "staircase"}
            and all(set(series) == set(DEFAULT_OMEGAS) for series in groups.values())
            and all(len(rows) == 11 for series in groups.values() for rows in series.values())):
        draw_overview(groups, metrics.with_name("overview.png"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metrics", type=Path, default=Path("results/metrics.csv"))
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    args = parser.parse_args()
    plot_sweep(args.metrics, args.data_dir)
