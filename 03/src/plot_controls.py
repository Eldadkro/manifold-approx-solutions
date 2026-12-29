"""Compare the initial control polygons before subdivision."""

from pathlib import Path

import numpy as np
from matplotlib.figure import Figure

from src.sweep import load_polygon


def draw_polygon(ax, points, title, color):
    closed = np.vstack((points, points[0]))  # close only for drawing
    ax.set_aspect('equal')
    ax.set(xlim=(-1.34, 1.34), ylim=(-1.30, 1.38))
    ticks = np.arange(-1, 1.1, 0.5)
    ax.set_xticks(ticks)
    ax.set_yticks(ticks)
    ax.tick_params(length=0, pad=7, colors='#58697c')
    ax.spines[:].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(color='#e6ebef')
    ax.axhline(0, color='#bdcad6', lw=1, zorder=0)
    ax.axvline(0, color='#bdcad6', lw=1, zorder=0)
    ax.fill(*points.T, color=color, alpha=0.09)
    ax.plot(*closed.T, lw=2.4, color=color)
    ax.scatter(*points.T, color=color, edgecolors='white', s=85, linewidth=1.5, zorder=3)
    ax.set_title(f'{title}  ·  {len(points)} vertices', color=color, weight='bold', pad=10)

    # Point each label away from its two neighboring vertices, including at notches.
    directions = 2 * points - np.roll(points, 1, axis=0) - np.roll(points, -1, axis=0)
    for i, (point, direction) in enumerate(zip(points, directions)):
        if not direction.any():
            # On a straight run, label along the outward normal (CCW order).
            dx, dy = point - points[i - 1]
            direction = np.array([dy, -dx])
        offset = 16 * direction / np.linalg.norm(direction)
        ax.annotate(f'$P_{{{i}}}$', point, xytext=offset, textcoords='offset points',
                    ha='center', va='center', fontsize=13, color='#172d42')


if __name__ == '__main__':
    fig = Figure(figsize=(16.5, 5.8), layout='constrained')
    left, middle, right = fig.subplots(1, 3)
    draw_polygon(left, load_polygon(Path('data/hexagon.csv')), 'Regular hexagon', '#007e77')
    draw_polygon(middle, load_polygon(Path('data/asymmetric.csv')), 'Asymmetric polygon', '#6747b4')
    draw_polygon(right, load_polygon(Path('data/staircase.csv')), 'Staircase', '#bd501c')
    fig.supxlabel('Initial control polygons  ·  Level 0  ·  Equal axis scales',
                  fontsize=11, color='#47596c')
    fig.savefig('results/control_polygons.png', dpi=160)
