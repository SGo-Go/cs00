# Copyright (C) 2026 SGo-Go. All rights reserved.
"""Matplotlib figures for the hardware lecture: memory latency, performance growth, Amdahl's law and the roofline."""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

GREEN, BLUE, AMBER, BROWN, GRAY = "#367c4b", "#4167a8", "#e6a23c", "#8c3f2d", "#6b7a80"
PALETTE = [BLUE, GREEN, AMBER, BROWN, GRAY]


def format_time(nanoseconds: float) -> str:
    """Format a duration given in nanoseconds with a Ukrainian unit, for example `100 мкс`."""
    for unit, factor in (("с", 1e9), ("мс", 1e6), ("мкс", 1e3)):
        if nanoseconds >= factor:
            return f"{nanoseconds / factor:.3g}".replace(".", ",") + f" {unit}"
    return f"{nanoseconds:.3g}".replace(".", ",") + " нс"


def latency_figure(times_ns: dict[str, float]) -> Figure:
    """Draw access times of memory levels as horizontal bars on a logarithmic axis."""
    figure, axes = plt.subplots(figsize=(8, 3.6), layout="constrained")
    names = list(times_ns)
    values = list(times_ns.values())
    axes.barh(names, values, color=[PALETTE[index % len(PALETTE)] for index in range(len(names))])
    axes.set_xscale("log")
    axes.invert_yaxis()
    axes.set_xlim(right=max(values) * 12)
    for position, value in enumerate(values):
        axes.text(value * 1.25, position, format_time(value), va="center", fontsize=9)
    axes.set_xlabel("Типовий час доступу, нс (логарифмічна шкала)")
    axes.grid(axis="x", alpha=0.3)
    return figure


def growth_figure(years: list[int], levels: list[float], labels: list[str]) -> Figure:
    """Draw cumulative single-thread performance as connected segments labelled with yearly growth rates."""
    figure, axes = plt.subplots(figsize=(8, 3.8), layout="constrained")
    for index, label in enumerate(labels):
        pair_years, pair_levels = years[index : index + 2], levels[index : index + 2]
        axes.plot(pair_years, pair_levels, marker="o", color=PALETTE[index % len(PALETTE)], linewidth=2.5)
        axes.annotate(
            label + " на рік",
            (sum(pair_years) / 2, (pair_levels[0] * pair_levels[1]) ** 0.5),
            textcoords="offset points",
            xytext=(8, -14),
            fontsize=9,
        )
    axes.set_yscale("log")
    axes.set_xlabel("Рік")
    axes.set_ylabel("Відносна продуктивність (логарифмічна шкала)")
    axes.grid(alpha=0.3)
    return figure


def amdahl_figure(processors: list[int], curves: dict[str, list[float]], limits: dict[str, float]) -> Figure:
    """Draw speedup curves for several parallel fractions together with their theoretical limits."""
    figure, axes = plt.subplots(figsize=(8, 4), layout="constrained")
    for index, (label, speedups) in enumerate(curves.items()):
        color = PALETTE[index % len(PALETTE)]
        axes.plot(processors, speedups, color=color, linewidth=2.2, label=label)
        axes.axhline(limits[label], color=color, linestyle="--", linewidth=1, alpha=0.7)
    axes.set_xscale("log", base=2)
    axes.set_yscale("log", base=2)
    axes.set_xlabel("Кількість процесорів $N$")
    axes.set_ylabel("Прискорення $S(N)$")
    axes.grid(alpha=0.3)
    axes.legend(loc="upper left")
    return figure


def roofline_figure(
    intensity: list[float],
    roof: list[float],
    kernels: dict[str, tuple[float, float]],
) -> Figure:
    """Draw the roofline of a device and the position of several kernels under it."""
    figure, axes = plt.subplots(figsize=(8, 4.4), layout="constrained")
    axes.plot(intensity, roof, color=BLUE, linewidth=2.5)
    points = list(kernels.values())
    axes.scatter([x for x, _ in points], [y for _, y in points], color=AMBER, edgecolor=BROWN, zorder=3, s=60)
    for name, (x, y) in kernels.items():
        axes.annotate(name, (x, y), textcoords="offset points", xytext=(6, -14), fontsize=9)
    axes.set_xscale("log")
    axes.set_yscale("log")
    axes.set_xlabel("Арифметична інтенсивність, FLOP/байт")
    axes.set_ylabel("Досяжна продуктивність, GFLOP/с")
    axes.grid(alpha=0.3, which="both")
    return figure


def energy_figure(energy_pj: dict[str, float]) -> Figure:
    """Draw energy per operation, cheapest first, on a logarithmic axis."""
    figure, axes = plt.subplots(figsize=(8, 3.8), layout="constrained")
    ordered = sorted(energy_pj.items(), key=lambda item: item[1])
    names = [name for name, _ in ordered]
    values = [value for _, value in ordered]
    axes.barh(range(len(names)), values, color=BLUE)
    axes.set_yticks(range(len(names)), labels=names)
    axes.invert_yaxis()
    axes.set_xscale("log")
    axes.set_xlim(right=max(values) * 8)
    for position, value in enumerate(values):
        axes.text(value * 1.25, position, f"{value:g}".replace(".", ",") + " пДж", va="center", fontsize=9)
    axes.set_xlabel("Енергія однієї операції, пДж (логарифмічна шкала)")
    axes.grid(axis="x", alpha=0.3)
    return figure
