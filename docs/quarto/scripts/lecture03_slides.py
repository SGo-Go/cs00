# Copyright (C) 2026 SGo-Go. All rights reserved.
"""Figures and Pandoc markup for the lecture 3 slides: entropy, waves, Hamming and Reed-Solomon codes, Caesar, RSA."""

import math
from fractions import Fraction
from itertools import combinations

import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.patches import Circle, FancyBboxPatch

BLUE, ORANGE, GREEN, RED, PURPLE, GREY = "#1565c0", "#ef6c00", "#2e7d32", "#c62828", "#6a1b9a", "#7a8aa3"
BROWN, PALE_RED = "#a64b34", "#fde8e6"
COMMANDS = ["↑", "←", "→", "↓"]

HAMMING_DATA_POSITIONS = (3, 5, 6, 7)
HAMMING_GROUPS = {1: (1, 3, 5, 7), 2: (2, 3, 6, 7), 4: (4, 5, 6, 7)}
HAMMING_COLORS = {1: BLUE, 2: PURPLE, 4: ORANGE}
HAMMING_CENTERS = {1: (-0.59, 0.35), 2: (0.59, 0.35), 4: (0.0, -0.65)}
HAMMING_SPOTS = {
    1: (-1.0, 0.71),
    2: (1.0, 0.71),
    3: (0.0, 0.77),
    4: (0.0, -1.29),
    5: (-0.55, -0.28),
    6: (0.55, -0.28),
    7: (0.0, 0.02),
}


def entropy(probabilities: list[float]) -> float:
    """Return the Shannon entropy in bits."""
    return max(0.0, -sum(p * math.log2(p) for p in probabilities if p > 0))


def average_length(probabilities: list[float], lengths: list[int]) -> float:
    """Return the expected code length in bits."""
    return sum(p * length for p, length in zip(probabilities, lengths, strict=True))


def entropy_figure(distributions: dict[str, list[float]]) -> Figure:
    """Draw one bar chart per distribution, titled with its entropy."""
    figure, axes_row = plt.subplots(1, len(distributions), figsize=(10, 3.4), sharey=True, layout="constrained")
    for axes, color, (name, probabilities) in zip(axes_row, [BLUE, ORANGE, GREEN], distributions.items(), strict=False):
        axes.bar(COMMANDS, probabilities, color=color)
        axes.set_title(f"{name}\nH = {entropy(probabilities):.2f}".replace(".", ","), fontsize=13)
        axes.set_ylim(0, 1)
        axes.set_yticks([])
        axes.tick_params(axis="x", labelsize=18, length=0)
        for side in ("top", "right", "left"):
            axes.spines[side].set_visible(False)
    return figure


def coding_cost_figure(probabilities: list[float], lengths: list[int]) -> Figure:
    """Compare fixed-length codes, a prefix code, and the entropy limit as horizontal bars."""
    fixed = math.ceil(math.log2(len(probabilities)))
    costs = {
        "Коди однакової довжини": float(fixed),
        "Коди Гаффмана": average_length(probabilities, lengths),
        "Ентропія — межа": entropy(probabilities),
    }
    figure, axes = plt.subplots(figsize=(10, 3.2), layout="constrained")
    axes.barh(list(costs), list(costs.values()), color=[GREY, ORANGE, GREEN])
    axes.invert_yaxis()
    axes.set_xlim(0, fixed * 1.2)
    for position, value in enumerate(costs.values()):
        axes.text(value + 0.03, position, f"{value:.2f} біта".replace(".", ","), va="center", fontsize=15)
    axes.tick_params(axis="y", labelsize=15, length=0)
    axes.set_xticks([])
    for side in ("top", "right", "bottom"):
        axes.spines[side].set_visible(False)
    return figure


def waves_figure(components: list[tuple[float, float]]) -> Figure:
    """Draw sine waves given as (amplitude, frequency) pairs and their sum below them."""
    xs = [i / 400 for i in range(401)]
    figure, axes_list = plt.subplots(len(components) + 1, 1, figsize=(8, 4.6), sharex=True, layout="constrained")
    total = [0.0] * len(xs)
    for axes, color, (amplitude, frequency) in zip(axes_list, [BLUE, GREEN, ORANGE], components, strict=False):
        ys = [amplitude * math.sin(2 * math.pi * frequency * x) for x in xs]
        total = [a + b for a, b in zip(total, ys, strict=True)]
        axes.plot(xs, ys, color=color, linewidth=2.6)
        axes.set_ylabel(f"{frequency:g} Гц", rotation=0, ha="right", va="center", color=color, fontweight="bold")
    axes_list[-1].plot(xs, total, color=BROWN, linewidth=3.2)
    axes_list[-1].set_ylabel("сума", rotation=0, ha="right", va="center", color=BROWN, fontweight="bold")
    for axes in axes_list:
        axes.set_yticks([])
        axes.set_xticks([])
        for side in ("top", "right", "bottom", "left"):
            axes.spines[side].set_visible(False)
    return figure


def hamming_encode(data: list[int]) -> list[int]:
    """Place four data bits on positions 3, 5, 6, 7 and choose parity bits 1, 2, 4 so every group is even."""
    word = [0] * 7
    for position, bit in zip(HAMMING_DATA_POSITIONS, data, strict=True):
        word[position - 1] = bit
    for parity, group in HAMMING_GROUPS.items():
        word[parity - 1] = sum(word[position - 1] for position in group) % 2
    return word


def hamming_failed(word: list[int]) -> dict[int, bool]:
    """Return which parity groups contain an odd number of ones."""
    return {parity: sum(word[position - 1] for position in group) % 2 == 1 for parity, group in HAMMING_GROUPS.items()}


def hamming_error_position(word: list[int]) -> int:
    """Read the failed checks as a binary number: the position of the flipped bit, or 0."""
    return sum(parity for parity, failed in hamming_failed(word).items() if failed)


def _hamming_circles(axes: Axes, failed: dict[int, bool]) -> None:
    """Draw the three parity circles with their labels; failed checks are red and dashed."""
    for parity, (cx, cy) in HAMMING_CENTERS.items():
        color = HAMMING_COLORS[parity]
        axes.add_patch(Circle((cx, cy), 1.0, facecolor=color, alpha=0.16, edgecolor="none"))
        axes.add_patch(
            Circle(
                (cx, cy),
                1.0,
                fill=False,
                edgecolor=RED if failed[parity] else color,
                linewidth=4 if failed[parity] else 2.5,
                linestyle="--" if failed[parity] else "-",
            )
        )
    for parity, (x, y) in {1: (-1.58, 1.29), 2: (1.58, 1.29), 4: (1.41, -1.65)}.items():
        axes.text(
            x,
            y,
            f"p{parity} {'✗' if failed[parity] else '✓'}",
            ha="center",
            fontsize=18,
            fontweight="bold",
            color=RED if failed[parity] else GREEN,
        )


def _hamming_nodes(axes: Axes, word: list[int], flipped: int | None) -> None:
    """Draw the seven bits: squares for parity bits, circles for data bits, red for the flipped one."""
    for position, (x, y) in HAMMING_SPOTS.items():
        hit = position == flipped
        edge = RED if hit else HAMMING_COLORS.get(position, GREY)
        face = PALE_RED if hit else "white"
        if position in HAMMING_GROUPS:
            axes.add_patch(
                FancyBboxPatch(
                    (x - 0.19, y - 0.19),
                    0.38,
                    0.38,
                    boxstyle="round,pad=0,rounding_size=0.07",
                    facecolor=face,
                    edgecolor=edge,
                    linewidth=3 if hit else 2,
                )
            )
        else:
            axes.add_patch(Circle((x, y), 0.2, facecolor=face, edgecolor=edge, linewidth=3 if hit else 2))
        axes.text(x, y, str(word[position - 1]), ha="center", va="center", fontsize=17, fontweight="bold")
        axes.text(x, y + 0.31, str(position), ha="center", fontsize=9, color=GREY)


def hamming_figure(data: list[int], flipped: int | None = None) -> Figure:
    """Draw the three parity circles with the seven bits; a flipped bit makes its circles red and dashed."""
    word = hamming_encode(data)
    if flipped is not None:
        word[flipped - 1] ^= 1
    figure, axes = plt.subplots(figsize=(5.4, 5.2))
    axes.set_aspect("equal")
    axes.axis("off")
    axes.set_xlim(-1.8, 1.8)
    axes.set_ylim(-1.9, 1.55)
    _hamming_circles(axes, hamming_failed(word))
    _hamming_nodes(axes, word, flipped)
    return figure


def interpolate(points: list[tuple[int, int]]) -> list[Fraction]:
    """Return the coefficients of the only polynomial of degree < len(points) through the points."""
    total = [Fraction(0)] * len(points)
    for i, (xi, yi) in enumerate(points):
        basis = [Fraction(1)]
        scale = Fraction(1)
        for j, (xj, _) in enumerate(points):
            if j == i:
                continue
            grown = [Fraction(0), *basis]
            for power, coefficient in enumerate(basis):
                grown[power] -= xj * coefficient
            basis = grown
            scale *= xi - xj
        for power, coefficient in enumerate(basis):
            total[power] += yi * coefficient / scale
    return total


def evaluate(coefficients: list[Fraction], x: float) -> float:
    """Evaluate c0 + c1*x + c2*x^2 + ... for a real x."""
    return float(sum(c * Fraction(x) ** power for power, c in enumerate(coefficients)))


def reed_solomon_decode(received: list[tuple[int, int]], k: int) -> list[Fraction] | None:
    """Find the curve of degree < k through all but at most (m - k) // 2 of the m received points."""
    m = len(received)
    if m < k:
        return None
    needed = m - (m - k) // 2
    for subset in combinations(received, k):
        coefficients = interpolate(list(subset))
        if sum(evaluate(coefficients, x) == y for x, y in received) >= needed:
            return coefficients
    return None


def _ring(axes: Axes, x: float, y: float, color: str) -> None:
    """Mark where a lost or corrupted point belongs."""
    axes.scatter([x], [y], s=300, facecolors="none", edgecolors=color, linestyles="--", linewidths=2, zorder=2)


def _reed_solomon_points(
    message: list[int], parity: int, lost: set[int], corrupted: set[int]
) -> tuple[list[int], dict[int, int]]:
    """Return the sent values and the received ones: lost points are missing and corrupted ones are shifted."""
    n = len(message) + parity
    values = [round(evaluate([Fraction(c) for c in message], x)) for x in range(n)]
    shift = max(3, round(0.4 * (max(values) - min(values))))
    received = {
        x: values[x] + (shift if x % 2 == 0 else -shift) if x in corrupted else values[x]
        for x in range(n)
        if x not in lost
    }
    return values, received


def _draw_received(axes: Axes, values: list[int], received: dict[int, int]) -> None:
    """Draw what arrived; dashed rings mark where lost or corrupted points belong."""
    for x, value in enumerate(values):
        if x not in received:
            _ring(axes, x, value, GREY)
        elif received[x] != value:
            axes.plot([x, x], [received[x], value], color=RED, linestyle=":")
            _ring(axes, x, value, GREY)
            axes.scatter([x], [received[x]], s=110, color=RED, zorder=3)
        else:
            axes.scatter([x], [value], s=110, color=BLUE, zorder=3)
    axes.set_title("Прийшло: пунктир — втрачене, червоне — зіпсоване", fontsize=11)


def _draw_decoded(axes: Axes, decoded: list[Fraction] | None, n: int, received: dict[int, int]) -> None:
    """Draw the recovered curve; points off the curve are errors and missing points are restored on it."""
    axes.set_title("Знайдена крива", fontsize=11)
    if decoded is None:
        axes.text(0.5, 0.5, "крива не знайдена", transform=axes.transAxes, ha="center", color=RED, fontsize=16)
        return
    grid = [i / 20 - 0.5 for i in range(20 * n + 1)]
    axes.plot(grid, [evaluate(decoded, x) for x in grid], color=GREEN, linewidth=3, alpha=0.8, zorder=1)
    for x in range(n):
        fitted = evaluate(decoded, x)
        if x not in received:
            _ring(axes, x, fitted, GREEN)
        elif fitted == received[x]:
            axes.scatter([x], [received[x]], s=110, color=GREEN, zorder=3)
        else:
            axes.plot([x, x], [received[x], fitted], color=RED, linestyle=":")
            _ring(axes, x, fitted, GREEN)
            axes.scatter([x], [received[x]], s=110, color=RED, zorder=3)


def reed_solomon_figure(message: list[int], parity: int, lost: set[int], corrupted: set[int]) -> Figure:
    """Draw the received points and the curve the receiver finds through them."""
    n = len(message) + parity
    values, received = _reed_solomon_points(message, parity, lost, corrupted)
    decoded = reed_solomon_decode(sorted(received.items()), len(message))
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.9), sharey=True, layout="constrained")
    _draw_received(left, values, received)
    _draw_decoded(right, decoded, n, received)
    for axes in (left, right):
        axes.set_xticks(range(n))
        axes.set_xlabel("позиція x")
        axes.set_xlim(-0.6, n - 0.4)
        for side in ("top", "right"):
            axes.spines[side].set_visible(False)
    return figure


def caesar_wheel_figure(alphabet: str, shift: int, used: str = "") -> Figure:
    """Draw two letter rings: the outer one plain, the inner one shifted; letters of the text are highlighted."""
    size = len(alphabet)
    figure, axes = plt.subplots(figsize=(5.2, 5.2))
    axes.set_aspect("equal")
    axes.axis("off")
    axes.set_xlim(-1.05, 1.05)
    axes.set_ylim(-1.05, 1.05)
    for radius, color in ((1.0, "#eceff1"), (0.78, "#cfd8dc"), (0.52, "white")):
        axes.add_patch(Circle((0, 0), radius, color=color))
    for index, letter in enumerate(alphabet):
        angle = 2 * math.pi * index / size
        for radius, char, color, hit in (
            (0.89, letter, RED, letter in used),
            (0.65, alphabet[(index + shift) % size], BLUE, letter in used),
        ):
            axes.text(
                radius * math.sin(angle),
                radius * math.cos(angle),
                char,
                ha="center",
                va="center",
                fontsize=15,
                fontweight="bold" if hit else "normal",
                color=color if hit else "#37474f",
            )
    axes.text(0, 0, f"+{shift}", ha="center", va="center", fontsize=28, color="#37474f")
    return figure


def rsa_figure(n: int, e: int) -> Figure:
    """Plot x against x^e mod n: the public key shuffles the numbers so that no pattern remains."""
    xs = list(range(1, n))
    figure, axes = plt.subplots(figsize=(5.4, 5.2), layout="constrained")
    axes.scatter(xs, [pow(x, e, n) for x in xs], c=xs, cmap="hsv", s=7)
    axes.set_xlabel("x — повідомлення")
    axes.set_ylabel(f"x^{e} mod {n} — шифротекст")
    for side in ("top", "right"):
        axes.spines[side].set_visible(False)
    return figure


def bits_markdown(bits: str, *classes: str) -> str:
    """Return Pandoc spans that show each bit as a box; the classes style the boxes."""
    attributes = " ".join(f".{name}" for name in ("bit", *classes))
    return " ".join(f"[{bit}]{{{attributes}}}" for bit in bits)


def xor_markdown(message: str, key: str) -> str:
    """Return Pandoc markup for the rows message, key, and their XOR."""
    cipher = "".join(str(int(a) ^ int(b)) for a, b in zip(message, key, strict=True))
    rows = (
        ("повідомлення", message, "blue"),
        ("ключ (випадковий) ⊕", key, "orange"),
        ("шифротекст =", cipher, "purple"),
    )
    return "\n\n".join(
        f"::: {{.xrow}}\n[{label}]{{.lab}}\n{bits_markdown(bits, color)}\n:::" for label, bits, color in rows
    )


def chips_markdown(word: str, start: int, alphabet: str) -> str:
    """Return Pandoc markup for a Caesar cipher whose shift grows by one after every letter."""
    size = len(alphabet)

    def chip(letter: str) -> str:
        return f'[{letter}]{{.chip style="--h:{round(360 * alphabet.index(letter) / size)}"}}'

    columns = []
    for index, letter in enumerate(word):
        shift = (start + index) % size
        cipher = alphabet[(alphabet.index(letter) + shift) % size]
        columns.append(f"::: {{.col}}\n{chip(letter)}\n[+{shift}]{{.shift}}\n{chip(cipher)}\n:::")
    return "::: {.chips}\n\n" + "\n\n".join(columns) + "\n\n:::\n"
