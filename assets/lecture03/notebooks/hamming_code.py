# Copyright (C) 2026 SGo-Go. All rights reserved.
# /// script
# requires-python = ">=3.12"
# dependencies = ["marimo>=0.25.2"]
# ///
"""Play with the Hamming (7, 4) code: three parity circles find and fix a single flipped bit."""

import marimo

__generated_with = "0.26.1"
app = marimo.App(width="full")

with app.setup(hide_code=True):
    from html import escape

    import marimo as mo

    DATA_POSITIONS = (3, 5, 6, 7)
    GROUPS = {1: (1, 3, 5, 7), 2: (2, 3, 6, 7), 4: (4, 5, 6, 7)}
    COLORS = {1: "#1565c0", 2: "#6a1b9a", 4: "#ef6c00"}
    GOOD = "#2e7d32"
    BAD = "#c62828"
    INK = "#1c2433"
    RADIUS = 85
    CENTERS = {1: (130, 120), 2: (230, 120), 4: (180, 205)}
    LABEL_SPOTS = {1: (46, 40), 2: (314, 40), 4: (300, 290)}
    SPOTS = {1: (95, 90), 2: (265, 90), 3: (180, 85), 4: (180, 260), 5: (133, 174), 6: (227, 174), 7: (180, 148)}


@app.function(hide_code=True)
def encode(data: list[int]) -> list[int]:
    """Place four data bits on positions 3, 5, 6, 7 and choose parity bits 1, 2, 4 so that every circle is even."""
    word = [0] * 7
    for position, bit in zip(DATA_POSITIONS, data, strict=True):
        word[position - 1] = bit
    for parity, group in GROUPS.items():
        word[parity - 1] = sum(word[position - 1] for position in group) % 2
    return word


@app.function(hide_code=True)
def failed_checks(word: list[int]) -> dict[int, bool]:
    """Return which parity circles contain an odd number of ones."""
    return {parity: sum(word[position - 1] for position in group) % 2 == 1 for parity, group in GROUPS.items()}


@app.function(hide_code=True)
def error_position(word: list[int]) -> int:
    """Read the failed checks as a binary number: it is the position of the flipped bit, or 0."""
    return sum(parity for parity, failed in failed_checks(word).items() if failed)


@app.function(hide_code=True)
def flip(word: list[int], positions: set[int]) -> list[int]:
    """Flip the bits on the given positions (counted from 1)."""
    return [bit ^ int(index + 1 in positions) for index, bit in enumerate(word)]


@app.function(hide_code=True)
def correct(word: list[int]) -> list[int]:
    """Flip back the bit that the checks point to."""
    position = error_position(word)
    return flip(word, {position}) if position else list(word)


@app.function(hide_code=True)
def data_text(word: list[int]) -> str:
    """Return the four data bits as text."""
    return "".join(str(word[position - 1]) for position in DATA_POSITIONS)


@app.function(hide_code=True)
def venn_svg(word: list[int], flipped: set[int], failed: dict[int, bool] | None = None) -> str:
    """Draw the three parity circles with the seven bits; failed checks get a red dashed outline."""
    parts = []
    for parity, (cx, cy) in CENTERS.items():
        broken = failed is not None and failed[parity]
        stroke = BAD if broken else COLORS[parity]
        dash = ' stroke-dasharray="7 5"' if broken else ""
        parts.append(
            f'<circle cx="{cx}" cy="{cy}" r="{RADIUS}" fill="{COLORS[parity]}" fill-opacity="0.16" '
            f'stroke="{stroke}" stroke-width="{4 if broken else 2.5}"{dash}/>'
        )
    for parity, (x, y) in LABEL_SPOTS.items():
        mark = "" if failed is None else (" ✗" if failed[parity] else " ✓")
        color = COLORS[parity] if failed is None else (BAD if failed[parity] else GOOD)
        parts.append(
            f'<text x="{x}" y="{y}" text-anchor="middle" font-size="18" font-weight="700" fill="{color}">'
            f"p{parity}{mark}</text>"
        )
    for position, (x, y) in SPOTS.items():
        hit = position in flipped
        fill = "#fde8e6" if hit else "#ffffff"
        edge = BAD if hit else (COLORS[position] if position in GROUPS else "#7a8aa3")
        width = 3.5 if hit else 2
        if position in GROUPS:
            shape = (
                f'<rect x="{x - 16}" y="{y - 16}" width="32" height="32" rx="6" '
                f'fill="{fill}" stroke="{edge}" stroke-width="{width}"/>'
            )
        else:
            shape = f'<circle cx="{x}" cy="{y}" r="17" fill="{fill}" stroke="{edge}" stroke-width="{width}"/>'
        parts.append(
            f'{shape}<text x="{x}" y="{y + 6}" text-anchor="middle" font-size="18" font-weight="700" '
            f'fill="{INK}">{word[position - 1]}</text>'
            f'<text x="{x}" y="{y - 21}" text-anchor="middle" font-size="10" fill="#6b7686">{position}</text>'
        )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="360" height="320" viewBox="0 0 360 320" role="img" '
        'aria-label="Три кола перевірок парності із сімома бітами" font-family="sans-serif" '
        f'style="max-width:100%">{"".join(parts)}</svg>'
    )


@app.function(hide_code=True)
def bits_row(word: list[int], flipped: set[int]) -> str:
    """Show the seven bits as boxes: squares for parity bits, grey for data bits, red for flipped bits."""
    cells = []
    for position in range(1, 8):
        color = COLORS.get(position, "#7a8aa3")
        hit = position in flipped
        role = f"p{position}" if position in GROUPS else "d"
        box = (
            f"margin-top:2px;width:38px;height:44px;line-height:44px;border-radius:8px;"
            f"border:{3 if hit else 2}px solid {BAD if hit else color};"
            f"background:{'#fde8e6' if hit else '#ffffff'};color:{INK};font:700 20px monospace"
        )
        cells.append(
            f'<div style="text-align:center;font:12px sans-serif;color:#6b7686">{position}'
            f'<div style="{box}">{word[position - 1]}</div><div style="color:{color}">{role}</div></div>'
        )
    return f'<div style="display:flex;gap:6px">{"".join(cells)}</div>'


@app.function(hide_code=True)
def checks_table(word: list[int]) -> str:
    """List the three parity checks with their positions, bits, and verdicts."""
    cell = "padding:6px 12px"
    rows = []
    for parity, group in GROUPS.items():
        bits = [word[position - 1] for position in group]
        ones = sum(bits)
        failed = ones % 2 == 1
        rows.append(
            f'<tr><td style="{cell};color:{COLORS[parity]};font:700 16px monospace">p{parity}</td>'
            f'<td style="{cell};font:14px monospace">{", ".join(map(str, group))}</td>'
            f'<td style="{cell};font:14px monospace">{" ".join(map(str, bits))}</td>'
            f'<td style="{cell}">{ones}: {"непарно" if failed else "парно"}</td>'
            f'<td style="{cell};color:{BAD if failed else GOOD};font-weight:700">'
            f"{'✗ → 1' if failed else '✓ → 0'}</td></tr>"
        )
    head = "".join(
        f'<th style="{cell};text-align:left;opacity:.7;font-weight:600">{title}</th>'
        for title in ("Перевірка", "Позиції", "Біти", "Одиниць", "Результат")
    )
    return f'<table style="border-collapse:collapse"><tr>{head}</tr>{"".join(rows)}</table>'


@app.function(hide_code=True)
def syndrome_html(failed: dict[int, bool]) -> str:
    """Show the check results p4 p2 p1 as binary digits and the position they point to."""
    digits = "".join(
        f'<div style="text-align:center"><div style="width:46px;height:54px;line-height:54px;border-radius:10px;'
        f'background:{BAD if failed[parity] else GOOD};color:#fff;font:700 26px monospace">{int(failed[parity])}</div>'
        f'<div style="color:{COLORS[parity]};font:700 13px monospace;margin-top:3px">p{parity}</div></div>'
        for parity in (4, 2, 1)
    )
    position = sum(parity for parity, broken in failed.items() if broken)
    verdict = f"= {position:03b}₂ = позиція <b>{position}</b>" if position else "= 000₂ = помилки немає"
    return (
        f'<div style="display:flex;gap:8px;align-items:center">{digits}'
        f'<span style="font-size:20px">{verdict}</span></div>'
    )


@app.function(hide_code=True)
def badge(ok: bool, good: str, bad: str) -> mo.Html:
    """Show a green check or a red cross with a message."""
    color, mark, text = (GOOD, "✓", good) if ok else (BAD, "✗", bad)
    return mo.Html(
        f'<div style="display:flex;align-items:center;gap:14px;padding:12px 18px;border-radius:12px;'
        f'background:{color}1f;border:2px solid {color}"><span style="font-size:34px;color:{color}">{mark}</span>'
        f'<b style="color:{color};font-size:16px">{escape(text)}</b></div>'
    )


@app.function(hide_code=True)
def cost_bars() -> str:
    """Compare how many bits each scheme sends for four data bits."""
    schemes = (
        ("Без захисту", 4, "#7a8aa3", "помилки не видно"),
        ("Біт парності", 5, COLORS[1], "помилку видно, але не знайти"),
        ("Код повторення ×3", 12, COLORS[4], "по одній помилці в кожній трійці"),
        ("Код Хемінга (7, 4)", 7, GOOD, "одна помилка на все слово"),
    )
    rows = "".join(
        f'<tr><td style="padding:4px 10px;white-space:nowrap">{name}</td>'
        f'<td style="width:45%"><div style="height:18px;width:{100 * bits / 12:.0f}%;border-radius:9px;'
        f'background:{color}"></div></td>'
        f'<td style="padding:4px 10px;font-size:13px">{bits} бітів: {note}</td></tr>'
        for name, bits, color, note in schemes
    )
    return f'<table style="width:100%;border-collapse:collapse">{rows}</table>'


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # Код Хемінга: пісочниця

    Код Хемінга (7, 4) додає до 4 бітів даних 3 біти парності й може **знайти та виправити** одну помилку.
    Кожна перевірка парності — це коло, а кожен біт лежить у своїй комбінації кіл.
    Якщо один біт зіпсовано, «зламаються» саме ті кола, до яких він належить, і ця комбінація стає його адресою.

    Три перевірки мають $2^3 = 8$ результатів: «усе гаразд» і сім адрес позицій.
    Тому трьох бітів парності якраз вистачає для семи позицій.

    Квадрат — біт парності, круг — біт даних, число над ним — позиція.
    """)


@app.cell(hide_code=True)
def _():
    bit_3 = mo.ui.switch(value=True, label="d₃")
    bit_5 = mo.ui.switch(value=False, label="d₅")
    bit_6 = mo.ui.switch(value=True, label="d₆")
    bit_7 = mo.ui.switch(value=True, label="d₇")
    mo.vstack(
        [
            mo.md("## 1. Оберіть 4 біти даних"),
            mo.hstack([bit_3, bit_5, bit_6, bit_7], justify="start", gap=2),
        ]
    )
    return bit_3, bit_5, bit_6, bit_7


@app.cell(hide_code=True)
def _(bit_3, bit_5, bit_6, bit_7):
    data = [int(bit_3.value), int(bit_5.value), int(bit_6.value), int(bit_7.value)]
    sent = encode(data)
    mo.vstack(
        [
            mo.md(
                "## 2. Кодування: додаємо три біти парності\n\n"
                "Біт парності добирають так, щоб у його колі було парне число одиниць."
            ),
            mo.hstack(
                [
                    mo.Html(venn_svg(sent, set())),
                    mo.vstack(
                        [
                            mo.md(f"Дані `{data_text(sent)}` стали кодовим словом `{''.join(map(str, sent))}`:"),
                            mo.Html(bits_row(sent, set())),
                        ]
                    ),
                ],
                justify="start",
                align="center",
                gap=3,
                wrap=True,
            ),
        ]
    )
    return (sent,)


@app.cell(hide_code=True)
def _():
    spots = {"немає": 0, **{f"позиція {position}": position for position in range(1, 8)}}
    first_error = mo.ui.dropdown(options=spots, value="позиція 5", label="Зіпсувати біт")
    second_error = mo.ui.dropdown(options=spots, value="немає", label="і ще один біт")
    mo.vstack(
        [
            mo.md("## 3. Канал псує біти\n\nЗіпсуйте один біт, а потім для досліду ще й другий."),
            mo.hstack([first_error, second_error], justify="start", gap=2),
        ]
    )
    return first_error, second_error


@app.cell(hide_code=True)
def _(first_error, second_error, sent):
    flipped = {position for position in (first_error.value, second_error.value) if position}
    received = flip(sent, flipped)
    failed = failed_checks(received)
    found = error_position(received)
    repaired = correct(received)
    restored = data_text(repaired) == data_text(sent)
    if not flipped:
        verdict = badge(True, "Помилок немає: усі три перевірки пройшли", "")
    elif restored:
        verdict = badge(
            True, f"Помилку на позиції {found} знайдено й виправлено: дані {data_text(sent)} відновлено", ""
        )
    else:
        verdict = badge(
            False, "", f"Помилок дві, а код розрахований на одну: він «виправив» позицію {found}, і дані зіпсовано"
        )
    mo.vstack(
        [
            mo.md("## 4. Одержувач перевіряє парність\n\nКоло з непарним числом одиниць червоне й позначене ✗."),
            mo.hstack(
                [
                    mo.vstack([mo.Html(venn_svg(received, flipped, failed)), mo.Html(bits_row(received, flipped))]),
                    mo.vstack(
                        [
                            mo.Html(checks_table(received)),
                            mo.md(
                                "Результати перевірок $p_4 p_2 p_1$, записані як двійкове число, "
                                "— це **адреса помилки**:"
                            ),
                            mo.Html(syndrome_html(failed)),
                        ],
                        gap=1.5,
                    ),
                ],
                justify="start",
                align="center",
                gap=3,
                wrap=True,
            ),
            mo.md("## 5. Виправлення\n\nОдержувач інвертує біт за адресою й читає дані з позицій 3, 5, 6, 7:"),
            mo.Html(bits_row(repaired, set())),
            verdict,
        ]
    )


@app.cell(hide_code=True)
def _():
    mo.vstack(
        [
            mo.md("## Скільки це коштує\n\nБіти, потрібні для передавання чотирьох бітів даних:"),
            mo.Html(cost_bars()),
        ]
    )


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Спробуйте самі

    1. Зіпсуйте по черзі кожну з позицій 1–7: чи завжди адреса збігається з номером позиції?
    2. Зіпсуйте біт парності (позицію 1, 2 або 4): чи знаходить код таку помилку?
    3. Зіпсуйте дві позиції: що відповідає код і чому він помиляється?
    4. Змінюйте дані й перевіряйте, що в кожному колі кодового слова парне число одиниць.
    5. Чому для 4 бітів даних потрібні саме 3 біти парності, а не 2?
    """)


if __name__ == "__main__":
    app.run()
