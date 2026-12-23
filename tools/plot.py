"""Draw debate.png: score per turn for each agent as detector."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402

# (colour, marker, x offset): the offset keeps both agents visible when scores are equal.
STYLES = (("#2a78d6", "o", -0.09, "-", 6), ("#eb6834", "s", 0.09, "--", 2))


def make_figure(labels: list[str], series: dict[str, list[float]]) -> Figure:
    """Build the graph, one side-by-side line per agent."""
    figure, axes = plt.subplots(figsize=(8, 5), dpi=150)
    for (agent, values), (colour, marker, shift, dash, width) in zip(series.items(), STYLES):
        xs = [i + shift for i in range(len(values))]
        axes.plot(xs, values, color=colour, marker=marker, markersize=10, linestyle=dash, linewidth=width,
                  label=f"{agent} as detector", clip_on=False)
        for x, value in zip(xs, values):
            axes.annotate(f"{value:.1f}", (x, value), textcoords="offset points",
                          xytext=(-8 if shift < 0 else 8, 10), ha="center", fontsize=9)
    axes.set_xticks(range(len(labels)), labels)
    axes.set_xlim(-0.5, len(labels) - 0.5)
    axes.set_ylim(-0.6, 11)
    axes.set_yticks(range(0, 11, 2))
    axes.set_xlabel("Round (difficulty)")
    axes.set_ylabel("Score (0-10)")
    axes.set_title("Catch the fake: score per turn")
    axes.grid(axis="y", color="#e5e5e5")
    axes.set_axisbelow(True)
    axes.spines[["top", "right"]].set_visible(False)
    axes.legend(loc="lower center", frameon=False, handlelength=4)
    figure.tight_layout()
    return figure


def save_plot(labels: list[str], series: dict[str, list[float]], path: Path) -> None:
    """Write the graph to a PNG file."""
    figure = make_figure(labels, series)
    figure.savefig(path)
    plt.close(figure)
