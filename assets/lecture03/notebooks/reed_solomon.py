# Copyright (C) 2026 SGo-Go. All rights reserved.
# /// script
# requires-python = ">=3.12"
# dependencies = ["marimo>=0.25.2"]
# ///
"""Play with Reed-Solomon codes: data are a polynomial, and any k of its n points bring the data back."""

import marimo

__generated_with = "0.26.1"
app = marimo.App(width="full")

with app.setup(hide_code=True):
    from fractions import Fraction
    from html import escape
    from itertools import combinations
    from typing import NamedTuple

    import marimo as mo

    BLUE = "#1565c0"
    RED = "#c62828"
    GREEN = "#2e7d32"
    GREY = "#7a8aa3"
    WIDTH, HEIGHT = 520, 300
    MARGIN = (48, 14, 16, 36)
    DOT_STYLES = {
        "good": (BLUE, BLUE),
        "agree": (GREEN, GREEN),
        "bad": (RED, RED),
        "lost": ("none", GREY),
        "fixed": ("#e6f4ea", GREEN),
    }
    LEGEND = {
        "good": (BLUE, "●", "дійшла"),
        "agree": (GREEN, "●", "лежить на кривій"),
        "bad": (RED, "●", "зіпсована"),
        "lost": (GREY, "○", "втрачена"),
        "fixed": (GREEN, "○", "відновлена"),
    }

    class Dot(NamedTuple):
        """A point of the codeword; kind is good, agree, bad, lost, or fixed."""

        x: int
        y: float
        kind: str
        truth: float | None = None


@app.function(hide_code=True)
def evaluate(coefficients: list[Fraction], x: Fraction | int) -> Fraction:
    """Evaluate c0 + c1*x + c2*x^2 + ... exactly."""
    result = Fraction(0)
    for coefficient in reversed(coefficients):
        result = result * x + coefficient
    return result


@app.function(hide_code=True)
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


@app.function(hide_code=True)
def decode(received: list[tuple[int, int]], k: int) -> list[Fraction] | None:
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


@app.function(hide_code=True)
def number_text(value: Fraction | float) -> str:
    """Show whole numbers without decimals and other numbers with at most two."""
    if isinstance(value, Fraction) and value.denominator == 1:
        return str(value.numerator)
    return f"{float(value):.2f}".rstrip("0").rstrip(".")


@app.function(hide_code=True)
def poly_text(coefficients: list[Fraction]) -> str:
    """Write the polynomial as text."""
    powers = {0: "", 1: "·x", 2: "·x²", 3: "·x³"}
    terms = [f"{number_text(c)}{powers[p]}" for p, c in enumerate(coefficients) if c != 0]
    return " + ".join(terms).replace("+ -", "− ") or "0"


@app.function(hide_code=True)
def curve_samples(coefficients: list[Fraction], n: int) -> list[tuple[float, float]]:
    """Sample the curve every 0.1 from x = -0.5 to x = n - 0.5."""
    return [(i / 10 - 0.5, float(evaluate(coefficients, Fraction(i, 10) - Fraction(1, 2)))) for i in range(10 * n + 1)]


@app.function(hide_code=True)
def y_bounds(n: int, curves: list[list[Fraction]], values: list[float]) -> tuple[float, float]:
    """Choose a vertical range that fits the curves and all the dots."""
    ys = values + [y for curve in curves for _, y in curve_samples(curve, n)]
    low, high = min(ys), max(ys)
    pad = max((high - low) * 0.12, 1.0)
    return low - pad, high + pad


@app.function(hide_code=True)
def chart_svg(
    n: int, dots: list[Dot], curve: list[Fraction] | None, color: str, bounds: tuple[float, float], note: str = ""
) -> str:
    """Draw the dots and the curve; a bad dot is joined by a red line to where the curve says it belongs."""
    left, right, top, bottom = MARGIN
    low, high = bounds

    def px(x: float) -> float:
        return left + (x + 0.5) / n * (WIDTH - left - right)

    def py(y: float) -> float:
        return HEIGHT - bottom - (y - low) / (high - low) * (HEIGHT - top - bottom)

    parts = [
        f'<rect x="{left}" y="{top}" width="{WIDTH - left - right}" height="{HEIGHT - top - bottom}" '
        'fill="none" stroke="#9aa5b1"/>'
    ]
    for step in range(5):
        y = low + (high - low) * step / 4
        parts.append(
            f'<line x1="{left}" x2="{WIDTH - right}" y1="{py(y):.1f}" y2="{py(y):.1f}" '
            'stroke="#9aa5b1" stroke-opacity=".3"/>'
            f'<text x="{left - 6}" y="{py(y) + 4:.1f}" text-anchor="end" font-size="11" opacity=".7">{y:.0f}</text>'
        )
    parts.extend(
        f'<text x="{px(x):.1f}" y="{HEIGHT - bottom + 15}" text-anchor="middle" font-size="12" opacity=".7">{x}</text>'
        for x in range(n)
    )
    parts.append(
        f'<text x="{(left + WIDTH - right) / 2}" y="{HEIGHT - 4}" text-anchor="middle" font-size="12" opacity=".7">'
        "позиція x</text>"
    )
    if curve is not None:
        points = " ".join(f"{px(x):.1f},{py(y):.1f}" for x, y in curve_samples(curve, n))
        parts.append(
            f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="3" stroke-opacity=".8" '
            'stroke-linejoin="round"/>'
        )
    for dot in dots:
        cx, cy = px(dot.x), py(dot.y)
        if dot.truth is not None:
            ty = py(dot.truth)
            ring = color if curve is not None else GREY
            parts.append(
                f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx:.1f}" y2="{ty:.1f}" stroke="{RED}" stroke-dasharray="3 3"/>'
                f'<circle cx="{cx:.1f}" cy="{ty:.1f}" r="9" fill="none" stroke="{ring}" stroke-width="2" '
                'stroke-dasharray="4 3"/>'
            )
        fill, stroke = DOT_STYLES[dot.kind]
        dash = ' stroke-dasharray="4 3"' if dot.kind == "lost" else ""
        parts.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="9" fill="{fill}" stroke="{stroke}" stroke-width="2.5"{dash}/>'
        )
        if dot.kind != "lost":
            parts.append(
                f'<text x="{cx:.1f}" y="{cy - 14:.1f}" text-anchor="middle" font-size="11" font-weight="700">'
                f"{number_text(dot.y)}</text>"
            )
    if note:
        parts.append(
            f'<text x="{WIDTH / 2}" y="{top + 24}" text-anchor="middle" font-size="16" font-weight="700" '
            f'fill="{RED}">{escape(note)}</text>'
        )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" '
        'role="img" aria-label="Точки кодового слова на графіку многочлена" font-family="sans-serif" '
        f'fill="currentColor" style="max-width:100%">{"".join(parts)}</svg>'
    )


@app.function(hide_code=True)
def legend_html(kinds: list[str]) -> str:
    """Explain the dot kinds that appear in a chart."""
    items = "".join(
        f'<span style="color:{LEGEND[kind][0]};margin-right:14px;white-space:nowrap">{LEGEND[kind][1]} '
        f"{LEGEND[kind][2]}</span>"
        for kind in kinds
    )
    return f'<div style="font-size:13px">{items}</div>'


@app.function(hide_code=True)
def budget_html(parity: int, lost: int, bad: int) -> str:
    """Show the budget of extra points: a loss costs one, an error costs two."""
    units = ["lost"] * lost + ["error"] * (2 * bad)
    boxes = []
    for index in range(max(parity, len(units))):
        kind = units[index] if index < len(units) else "free"
        over = index >= parity
        color = {"lost": GREY, "error": RED}.get(kind, "#cbd5e1")
        fill = "transparent" if kind == "free" else color
        border = f"2px {'dashed' if over or kind == 'free' else 'solid'} {RED if over else color}"
        boxes.append(f'<div style="width:34px;height:34px;border-radius:8px;border:{border};background:{fill}"></div>')
    fits = len(units) <= parity
    verdict = f"{lost}×1 + {bad}×2 = {len(units)} {'≤' if fits else '>'} {parity}"
    return (
        f'<div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap">{"".join(boxes)}'
        f'<span style="margin-left:12px;font:700 16px monospace;color:{GREEN if fits else RED}">{verdict}</span></div>'
    )


@app.function(hide_code=True)
def coefficients_row(message: list[Fraction], decoded: list[Fraction] | None) -> str:
    """Show the recovered coefficients; green if they equal the sent data and red otherwise."""
    cells = []
    for index, original in enumerate(message):
        value = decoded[index] if decoded is not None else None
        color = GREEN if value == original else RED
        text = "?" if value is None else number_text(value)
        cells.append(
            f'<div style="text-align:center;font:12px sans-serif;opacity:.8">c{index}'
            f'<div style="margin-top:2px;min-width:46px;height:44px;line-height:44px;border-radius:8px;'
            f'padding:0 6px;background:{color};color:#fff;font:700 20px monospace">{text}</div></div>'
        )
    return f'<div style="display:flex;gap:6px">{"".join(cells)}</div>'


@app.function(hide_code=True)
def badge(ok: bool, good: str, bad: str) -> mo.Html:
    """Show a green check or a red cross with a message."""
    color, mark, text = (GREEN, "✓", good) if ok else (RED, "✗", bad)
    return mo.Html(
        f'<div style="display:flex;align-items:center;gap:14px;padding:12px 18px;border-radius:12px;'
        f'background:{color}1f;border:2px solid {color}"><span style="font-size:34px;color:{color}">{mark}</span>'
        f'<b style="color:{color};font-size:16px">{escape(text)}</b></div>'
    )


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # Код Ріда–Соломона: пісочниця

    **Дві точки задають пряму, три — параболу, $k$ точок — многочлен степеня $k-1$.**
    На цьому тримається код Ріда–Соломона.
    Дані — коефіцієнти многочлена, а відправник передає його значення в $n > k$ точках.
    Одержувач відновлює многочлен із будь-яких $k$ точок, тож дані переживають втрати й помилки.

    Тут числа дійсні, щоб було видно криву.
    Справжні коди (QR-коди, CD, DVD) працюють у скінченному полі, але ідея та сама.
    """)


@app.cell(hide_code=True)
def _():
    digits = mo.ui.text(value="314", label="Дані: 2–4 цифри", max_length=4)
    parity = mo.ui.slider(1, 6, value=4, label="Додаткових точок $n-k$", show_value=True)
    mo.vstack([mo.md("## 1. Дані й надлишок"), mo.hstack([digits, parity], justify="start", gap=2)])
    return digits, parity


@app.cell(hide_code=True)
def _(digits, parity):
    mo.stop(
        not (digits.value.isascii() and digits.value.isdigit() and 2 <= len(digits.value) <= 4),
        mo.callout(mo.md("Введіть від 2 до 4 цифр."), kind="warn"),
    )
    message = [Fraction(int(digit)) for digit in digits.value]
    k = len(message)
    n = k + parity.value
    values = [int(evaluate(message, x)) for x in range(n)]
    sent_bounds = y_bounds(n, [message], [float(value) for value in values])
    mo.vstack(
        [
            mo.md(
                "## 2. Кодування: многочлен і його значення\n\n"
                f"Дані — коефіцієнти многочлена: `m(x) = {poly_text(message)}`. "
                f"Відправник передає значення `m(x)` у $n = {n}$ точках."
            ),
            mo.Html(chart_svg(n, [Dot(x, y, "good") for x, y in enumerate(values)], message, BLUE, sent_bounds)),
            mo.md(f"Будь-які $k = {k}$ з цих точок однозначно задають криву, а отже й дані."),
        ]
    )
    return k, message, n, values


@app.cell(hide_code=True)
def _(n):
    positions = {str(x): x for x in range(n)}
    lost_picker = mo.ui.multiselect(options=positions, value=["1"], label="Втратити точки")
    bad_picker = mo.ui.multiselect(options=positions, value=["2"], label="Зіпсувати точки")
    mo.vstack(
        [
            mo.md(
                "## 3. Канал псує дані\n\n"
                "Втрачені точки до одержувача не доходять, а зіпсовані доходять із хибним значенням."
            ),
            mo.hstack([lost_picker, bad_picker], justify="start", gap=2),
        ]
    )
    return bad_picker, lost_picker


@app.cell(hide_code=True)
def _(bad_picker, k, lost_picker, message, n, values):
    lost = set(lost_picker.value)
    bad = set(bad_picker.value) - lost
    shift = max(3, round(0.4 * (max(values) - min(values))))
    received: dict[int, int] = {}
    for x in range(n):
        if x not in lost:
            received[x] = values[x] + (shift if x % 2 == 0 else -shift) if x in bad else values[x]
    decoded = decode(sorted(received.items()), k)

    received_dots: list[Dot] = []
    for x in range(n):
        if x in lost:
            received_dots.append(Dot(x, values[x], "lost"))
        elif x in bad:
            received_dots.append(Dot(x, received[x], "bad", values[x]))
        else:
            received_dots.append(Dot(x, values[x], "good"))

    decoded_dots: list[Dot] = []
    fitted: list[Fraction] = []
    if decoded is None:
        decoded_dots = received_dots
    else:
        fitted = [evaluate(decoded, x) for x in range(n)]
        for x in range(n):
            if x in lost:
                decoded_dots.append(Dot(x, float(fitted[x]), "fixed"))
            elif fitted[x] == received[x]:
                decoded_dots.append(Dot(x, received[x], "agree"))
            else:
                decoded_dots.append(Dot(x, received[x], "bad", float(fitted[x])))
    heights = [float(height) for height in [*values, *received.values(), *fitted]]
    view = y_bounds(n, [] if decoded is None else [decoded], heights)

    if decoded is None:
        verdict = badge(False, "", "Крива не знайдена: втрат і помилок забагато, дані не відновити")
    elif decoded == message:
        verdict = badge(True, f"Дані відновлено: m(x) = {poly_text(decoded)}", "")
    else:
        verdict = badge(False, "", "Код «відновив» інші дані: втрат і помилок було більше, ніж він здатен подолати")

    mo.vstack(
        [
            mo.md(
                "## 4. Одержувач відновлює криву\n\n"
                "Додаткові точки — це бюджет. Втрату видно одразу, бо відомо, якої точки немає, і вона коштує 1. "
                "Помилку ще треба знайти, тому вона коштує 2."
            ),
            mo.Html(budget_html(n - k, len(lost), len(bad))),
            mo.hstack(
                [
                    mo.vstack(
                        [
                            mo.md("**Прийшло**"),
                            mo.Html(chart_svg(n, received_dots, None, GREY, view)),
                            mo.Html(legend_html(["good", "bad", "lost"])),
                        ]
                    ),
                    mo.vstack(
                        [
                            mo.md("**Знайдена крива**"),
                            mo.Html(
                                chart_svg(
                                    n,
                                    decoded_dots,
                                    decoded,
                                    GREEN,
                                    view,
                                    "" if decoded is not None else "крива не знайдена",
                                )
                            ),
                            mo.Html(legend_html(["agree", "bad", "fixed"])),
                        ]
                    ),
                ],
                justify="start",
                gap=2,
                wrap=True,
            ),
            mo.md(
                "Одержувач перебрав криві через різні набори з $k$ точок і взяв ту, що проходить майже через усі "
                "прийняті точки. Точки, які лежать осторонь, і є помилками."
            ),
            mo.md("**Відновлені дані (коефіцієнти кривої):**"),
            mo.Html(coefficients_row(message, decoded)),
            verdict,
        ]
    )


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Спробуйте самі

    1. Втратіть стільки точок, скільки дозволяє бюджет $n-k$, і відновіть дані. Потім втратьте ще одну.
    2. Зіпсуйте одну точку: куди тягнеться червона лінія і що це за кільце?
    3. Зіпсуйте стільки точок, щоб бюджет вичерпався точно, а потім на одну більше. Що станеться з кривою?
    4. Зіпсуйте точку, не втрачаючи жодної, за $n-k = 1$ і за $n-k = 2$. Чому в першому випадку дані не відновити?
    5. Чому помилка коштує вдвічі дорожче за втрату?
    """)


if __name__ == "__main__":
    app.run()
