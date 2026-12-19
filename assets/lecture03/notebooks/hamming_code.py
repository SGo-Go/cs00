# Copyright (C) 2026 SGo-Go. All rights reserved.
# /// script
# requires-python = ">=3.12"
# dependencies = ["marimo>=0.25.2"]
# ///
"""Play with Hamming codes on a grid: XOR and parity checks give the address of a flipped bit."""

import marimo

__generated_with = "0.26.1"
app = marimo.App(width="full")

with app.setup(hide_code=True):
    from functools import reduce
    from html import escape
    from itertools import accumulate
    from operator import xor

    import marimo as mo

    COLORS = {1: "#1565c0", 2: "#6a1b9a", 4: "#ef6c00", 8: "#00838f"}
    GOOD = "#2e7d32"
    WARN = "#ef6c00"
    BAD = "#c62828"
    INK = "#1c2433"
    GREY = "#7a8aa3"
    DEFAULT_DATA = (1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 0)


@app.function(hide_code=True)
def slot(name: str) -> str:
    """Return the placeholder that marimo replaces with the UI element of that name."""
    return "{" + name + "}"


@app.function(hide_code=True)
def parity_positions(size: int) -> list[int]:
    """Parity bits sit on the powers of two."""
    return [position for position in (1, 2, 4, 8) if position < size]


@app.function(hide_code=True)
def data_positions(size: int) -> list[int]:
    """Return the cells that hold data bits: all but the parity cells and cell 0."""
    return [position for position in range(1, size) if position not in parity_positions(size)]


@app.function(hide_code=True)
def ones_xor(word: list[int]) -> int:
    """XOR the numbers of all cells that hold a one: 0 for a valid word, else the address of the error."""
    return reduce(xor, (position for position, bit in enumerate(word) if bit), 0)


@app.function(hide_code=True)
def encode(data: list[int], size: int) -> list[int]:
    """Place the data, choose parity bits so that the XOR of the ones is 0, then make the total parity even."""
    word = [0] * size
    for position, bit in zip(data_positions(size), data, strict=True):
        word[position] = bit
    address = ones_xor(word)
    for parity in parity_positions(size):
        word[parity] = int((address & parity) != 0)
    word[0] = sum(word) % 2
    return word


@app.function(hide_code=True)
def group_checks(word: list[int]) -> dict[int, bool]:
    """Return which group checks fail: group p holds the cells whose number has the binary digit p."""
    return {
        parity: sum(bit for position, bit in enumerate(word) if position & parity) % 2 == 1
        for parity in parity_positions(len(word))
    }


@app.function(hide_code=True)
def diagnose(word: list[int]) -> str:
    """Read the address and the total parity: none, single, overall (error in cell 0), or double."""
    odd = sum(word) % 2 == 1
    if ones_xor(word) == 0:
        return "overall" if odd else "none"
    return "single" if odd else "double"


@app.function(hide_code=True)
def flip(word: list[int], positions: set[int]) -> list[int]:
    """Flip the bits in the given cells."""
    return [bit ^ int(index in positions) for index, bit in enumerate(word)]


@app.function(hide_code=True)
def repair(word: list[int]) -> list[int]:
    """Flip back the cell that the address points to, or cell 0 when only the total parity is wrong."""
    kind = diagnose(word)
    if kind == "single":
        return flip(word, {ones_xor(word)})
    return flip(word, {0}) if kind == "overall" else list(word)


@app.function(hide_code=True)
def data_bits(word: list[int]) -> list[int]:
    """Read the data bits of a word."""
    return [word[position] for position in data_positions(len(word))]


@app.function(hide_code=True)
def role_color(position: int) -> str:
    """Color of a cell: its group color for p1, p2, p4, p8; dark for p0; grey for data."""
    return COLORS.get(position, INK if position == 0 else GREY)


@app.function(hide_code=True)
def role_name(position: int) -> str:
    """Name of a cell's role: p0, p1, p2, p4, p8, or d for data."""
    if position == 0:
        return "p0"
    return f"p{position}" if position in COLORS else "d"


@app.function(hide_code=True)
def cell_html(position: int, content: str, size: int, group: int | None = None, hit: bool = False) -> str:
    """Draw one grid cell: its number in decimal and binary, its content, and its role."""
    marked = group or 0
    tint = "#ffffff"
    if hit:
        tint = "#fde8e6"
    elif marked and position & marked:
        tint = f"{COLORS[marked]}2e"
    places = (size - 1).bit_length()
    binary = "".join(
        f'<b style="color:{COLORS[marked]};font-size:15px">{digit}</b>'
        if marked == 1 << (places - 1 - index)
        else digit
        for index, digit in enumerate(format(position, f"0{places}b"))
    )
    color = BAD if hit else role_color(position)
    return (
        f'<div style="box-sizing:border-box;padding:5px 0;text-align:center;border-radius:10px;'
        f'border:3px solid {color};background:{tint}">'
        f'<div style="font:11px monospace;color:#6b7686">{position} · {binary}</div>'
        f'<div style="font:700 26px monospace;color:{INK};height:38px;line-height:38px">{content}</div>'
        f'<div style="font:700 12px sans-serif;color:{role_color(position)}">{role_name(position)}</div></div>'
    )


@app.function(hide_code=True)
def grid_html(cells: list[str]) -> str:
    """Lay the cells out four per row."""
    return f'<div style="display:grid;grid-template-columns:repeat(4,86px);gap:8px">{"".join(cells)}</div>'


@app.function(hide_code=True)
def word_grid(word: list[int], group: int | None = None, hit: set[int] | None = None) -> mo.Html:
    """Show a word as a grid; cells in `hit` get a red frame and cells in `group` a colored background."""
    marks = hit or set()
    cells = [cell_html(position, str(bit), len(word), group, position in marks) for position, bit in enumerate(word)]
    return mo.Html(grid_html(cells))


@app.function(hide_code=True)
def checkbox_grid(size: int, positions: list[int], ticked: set[int]) -> mo.ui.batch:
    """Show a grid with a checkbox in each listed cell; the value is read with ticked_bits."""
    boxes = {f"b{position}": mo.ui.checkbox(value=position in ticked) for position in positions}
    cells = [
        cell_html(position, slot(f"b{position}") if position in positions else "·", size) for position in range(size)
    ]
    return mo.Html(grid_html(cells)).batch(**boxes)


@app.function(hide_code=True)
def ticked_bits(grid: mo.ui.batch, positions: list[int]) -> list[int]:
    """Read the checkboxes of a checkbox_grid as bits."""
    return [int(grid.value[f"b{position}"]) for position in positions]


@app.function(hide_code=True)
def switch_row(defaults: tuple[int, ...]) -> mo.ui.batch:
    """Show a row of numbered switches."""
    boxes = {f"s{index}": mo.ui.switch(value=bool(bit), label=str(index + 1)) for index, bit in enumerate(defaults)}
    row = "".join(f"<div>{slot(name)}</div>" for name in boxes)
    return mo.Html(f'<div style="display:flex;gap:16px">{row}</div>').batch(**boxes)


@app.function(hide_code=True)
def bit_box(content: str, color: str = GREY, hit: bool = False, label: str = "") -> str:
    """Draw one bit as a box with a small label above it."""
    return (
        f'<div style="text-align:center;font:11px sans-serif;color:#6b7686">{label or "&nbsp;"}'
        f'<div style="width:44px;height:48px;line-height:48px;border-radius:8px;'
        f"border:{3 if hit else 2}px solid {BAD if hit else color};background:{'#fde8e6' if hit else '#ffffff'};"
        f'color:{INK};font:700 20px monospace">{content}</div></div>'
    )


@app.function(hide_code=True)
def flex_row(items: list[str] | str) -> mo.Html:
    """Put boxes in a row; a ready string is used as it is."""
    inner = items if isinstance(items, str) else "".join(items)
    return mo.Html(f'<div style="display:flex;align-items:flex-end;gap:0">{inner}</div>')


@app.function(hide_code=True)
def xor_chain(bits: list[int]) -> mo.Html:
    """Show the bits and, below them, the XOR of all bits up to that place."""
    running = list(accumulate(bits, xor))
    plus = '<div style="width:28px;height:48px;line-height:48px;text-align:center;font:700 20px monospace">⊕</div>'
    blank = '<div style="width:28px"></div>'
    top = plus.join(bit_box(str(bit), label=str(index + 1)) for index, bit in enumerate(bits))
    bottom = blank.join(
        bit_box(str(bit), COLORS[1] if index < len(bits) - 1 else GOOD) for index, bit in enumerate(running)
    )
    return mo.vstack([flex_row(top), flex_row(bottom)], gap=0.3)


@app.function(hide_code=True)
def checks_table(word: list[int]) -> str:
    """List every group check and the total check with their cells, number of ones, and verdicts."""
    size = len(word)
    checks = [
        (f"p{parity}", COLORS[parity], [i for i in range(size) if i & parity]) for parity in parity_positions(size)
    ]
    checks.append(("p0", INK, list(range(size))))
    cell = "padding:5px 10px"
    rows = []
    for name, color, cells in checks:
        ones = sum(word[i] for i in cells)
        failed = ones % 2 == 1
        shown = "усі" if name == "p0" else ", ".join(map(str, cells))
        verdict = (
            f'<td style="{cell};color:{BAD if failed else GOOD};font-weight:700">{"✗ → 1" if failed else "✓ → 0"}</td>'
        )
        rows.append(
            f'<tr><td style="{cell};color:{color};font:700 16px monospace">{name}</td>'
            f'<td style="{cell};font:13px monospace">{shown}</td>'
            f'<td style="{cell}">{ones}: {"непарно" if failed else "парно"}</td>{verdict}</tr>'
        )
    head = "".join(
        f'<th style="{cell};text-align:left;opacity:.7;font-weight:600">{title}</th>'
        for title in ("Перевірка", "Клітинки", "Одиниць", "Результат")
    )
    return f'<table style="border-collapse:collapse"><tr>{head}</tr>{"".join(rows)}</table>'


@app.function(hide_code=True)
def syndrome_html(word: list[int]) -> str:
    """Show the group checks, the oldest on the left, as binary digits and the cell they point to."""
    failed = group_checks(word)
    digits = "".join(
        f'<div style="text-align:center"><div style="width:46px;height:54px;line-height:54px;border-radius:10px;'
        f'background:{BAD if failed[parity] else GOOD};color:#fff;font:700 26px monospace">{int(failed[parity])}</div>'
        f'<div style="color:{COLORS[parity]};font:700 13px monospace;margin-top:3px">p{parity}</div></div>'
        for parity in sorted(failed, reverse=True)
    )
    address = ones_xor(word)
    verdict = f"= {address:0{len(failed)}b}₂ = клітинка <b>{address}</b>" if address else "= 0: адреси немає"
    return (
        f'<div style="display:flex;gap:8px;align-items:center">{digits}'
        f'<span style="font-size:20px">{verdict}</span></div>'
    )


@app.function(hide_code=True)
def badge(kind: str, text: str) -> mo.Html:
    """Show a message in green (ok), orange (warn), or red (bad)."""
    color, mark = {"ok": (GOOD, "✓"), "warn": (WARN, "!"), "bad": (BAD, "✗")}[kind]
    return mo.Html(
        f'<div style="display:flex;align-items:center;gap:14px;padding:12px 18px;border-radius:12px;'
        f'background:{color}1f;border:2px solid {color}"><span style="font-size:34px;color:{color}">{mark}</span>'
        f'<b style="color:{color};font-size:16px">{escape(text)}</b></div>'
    )


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # Код Хемінга: від XOR до таблиці адрес

    Код Хемінга не лише помічає помилку, а й **вказує її адресу**.
    Зошит іде за відео 3Blue1Brown.
    Спершу XOR і біт парності, потім таблиця з номерами клітинок, перевірки за групами та клітинка 0 для двох помилок.
    """)


@app.cell(hide_code=True)
def _():
    xor_form = switch_row((1, 0, 1, 1, 0, 0))
    mo.vstack(
        [
            mo.md(r"""
            ## 1. XOR і парність

            **XOR** ($\oplus$) дає `1`, коли біти різні, і `0`, коли однакові:

            | $a$ | $b$ | $a \oplus b$ |
            | - | - | - |
            | 0 | 0 | 0 |
            | 0 | 1 | 1 |
            | 1 | 0 | 1 |
            | 1 | 1 | 0 |

            Звідси $a \oplus a = 0$ і $a \oplus 0 = a$: двічі застосований XOR скасовується.
            XOR кількох бітів дорівнює `1`, якщо серед них непарне число одиниць, і `0`, якщо парне.
            Це і є **парність**.

            Перемикайте біти.
            Верхній ряд — біти, нижній — XOR усіх бітів до цього місця, зліва направо.
            """),
            xor_form,
        ]
    )
    return (xor_form,)


@app.cell(hide_code=True)
def _(xor_form):
    xor_bits = [int(value) for value in xor_form.value.values()]
    parity_bit = reduce(xor, xor_bits)
    mo.vstack(
        [
            xor_chain(xor_bits),
            mo.md(
                f"Одиниць: **{sum(xor_bits)}**, тож XOR усіх бітів дорівнює **{parity_bit}**.  \n"
                f"Додамо його сьомим бітом, і в слові завжди буде парне число одиниць."
            ),
        ]
    )
    return parity_bit, xor_bits


@app.cell(hide_code=True)
def _():
    _spots = {"немає": 0, **{f"біт {index}": index for index in range(1, 8)}}
    first_error = mo.ui.dropdown(options=_spots, value="біт 3", label="Канал псує")
    second_error = mo.ui.dropdown(options=_spots, value="немає", label="і ще")
    mo.vstack(
        [
            mo.md(
                "## 2. Біт парності: помилку видно, але де?\n\n"
                "Одержувач знову рахує XOR усіх семи бітів.\n"
                "Зіпсуйте один біт, а потім для досліду ще й другий."
            ),
            mo.hstack([first_error, second_error], justify="start", gap=2),
        ]
    )
    return first_error, second_error


@app.cell(hide_code=True)
def _(first_error, parity_bit, second_error, xor_bits):
    _sent = [*xor_bits, parity_bit]
    _hit = {value - 1 for value in (first_error.value, second_error.value) if value}
    _got = flip(_sent, _hit)
    _total = reduce(xor, _got)
    if not _hit:
        _verdict = badge("ok", "Усе гаразд: XOR усіх семи бітів дорівнює 0")
    elif _total:
        _verdict = badge(
            "warn", "XOR = 1: парність порушена, тож помилку видно, але вона може бути в будь-якому з семи бітів"
        )
    else:
        _verdict = badge("bad", "Дві помилки скасували одна одну: XOR = 0, і помилки не видно")
    mo.vstack(
        [
            mo.md("Надіслано:"),
            flex_row(
                [bit_box(str(bit), COLORS[1] if i == 6 else GREY, label=str(i + 1)) for i, bit in enumerate(_sent)]
            ),
            mo.md("Прийшло:"),
            flex_row(
                [
                    bit_box(str(bit), COLORS[1] if i == 6 else GREY, i in _hit, label=str(i + 1))
                    for i, bit in enumerate(_got)
                ]
            ),
            _verdict,
            mo.md("Один біт парності каже лише «так» чи «ні», але не *де* помилка."),
        ]
    )


@app.cell(hide_code=True)
def _():
    size = mo.ui.radio(
        options={"2 × 4: 8 клітинок": 8, "4 × 4: 16 клітинок": 16},
        value="4 × 4: 16 клітинок",
        inline=True,
        label="Розмір таблиці:",
    )
    mo.vstack(
        [
            mo.md(r"""
            ## 3. Таблиця адрес: кілька перевірок замість однієї

            Розкладемо біти по таблиці й пронумеруємо клітинки зліва направо, зверху вниз.
            Під кожним номером записано його двійкову форму: старші цифри — це рядок, молодші — стовпець.

            Замість однієї перевірки зробимо кілька, кожну для своєї половини клітинок.
            Перевірка **p1** охоплює клітинки, у номері яких остання цифра дорівнює 1.
            Перевірка **p2** охоплює клітинки, у номері яких друга з кінця цифра дорівнює 1, і так далі.
            Так p1 і p2 дивляться на стовпці, а p4 і p8 — на рядки.

            Кожна перевірка відповідає на одне питання: «чи є помилка в цій половині?».
            Це **двійковий пошук**, а відповіді складаються в двійкову адресу клітинки.
            """),
            size,
        ]
    )
    return (size,)


@app.cell(hide_code=True)
def _(size):
    n = size.value
    return (n,)


@app.cell(hide_code=True)
def _(n):
    group_choice = mo.ui.radio(
        options={f"p{parity}": parity for parity in parity_positions(n)}, value="p1", inline=True, label="Біт парності:"
    )
    group_choice
    return (group_choice,)


@app.cell(hide_code=True)
def _(group_choice, n):
    _group = group_choice.value
    _place = {1: "остання", 2: "друга з кінця", 4: "третя з кінця", 8: "четверта з кінця"}[_group]
    _cells = [cell_html(position, "●" if position & _group else "", n, _group) for position in range(n)]
    mo.hstack(
        [
            mo.Html(grid_html(_cells)),
            mo.md(
                f"**p{_group}** охоплює клітинки, у номері яких {_place} цифра дорівнює 1.  \n"
                f"Це рівно {n // 2} із {n} клітинок.  \n"
                f"Сама клітинка {_group} має в номері лише одну одиницю, тож лежить тільки в цій групі."
            ),
        ],
        justify="start",
        align="center",
        gap=3,
        wrap=True,
    )


@app.cell(hide_code=True)
def _(n):
    data_grid = checkbox_grid(
        n,
        data_positions(n),
        {position for position, bit in zip(data_positions(n), DEFAULT_DATA, strict=False) if bit},
    )
    mo.vstack(
        [
            mo.md(r"""
            ## 4. Кодування: куди ставити біти парності

            Біти парності ставимо на позиції 1, 2, 4, 8 — степені двійки.
            Номер такої клітинки має рівно одну одиницю, тож вона входить лише в одну групу.
            Тому кожен біт парності добирають незалежно від інших.
            Клітинка 0 не входить у жодну групу, бо її номер без одиниць: її збережемо для загальної парності.
            Решту клітинок займають дані.

            Поставте галочки на бітах даних:
            """),
            data_grid,
        ]
    )
    return (data_grid,)


@app.cell(hide_code=True)
def _(data_grid, n):
    sent = encode(ticked_bits(data_grid, data_positions(n)), n)
    _ones = " ⊕ ".join(str(position) for position, bit in enumerate(sent) if bit) or "—"
    mo.vstack(
        [
            mo.md(
                "Кожен біт парності вибрано так, щоб у його групі було парне число одиниць, "
                "а p0 доповнює до парного всі клітинки разом:"
            ),
            mo.hstack(
                [word_grid(sent), mo.Html(checks_table(sent))], justify="start", align="center", gap=3, wrap=True
            ),
            mo.md(
                "Те саме можна сказати одним рядком: "
                "у кодовому слові XOR номерів усіх клітинок з одиницями дорівнює нулю.  \n"
                f"Тут: `{_ones}` = **{ones_xor(sent)}**."
            ),
        ]
    )
    return (sent,)


@app.cell(hide_code=True)
def _(n):
    noise_grid = checkbox_grid(n, list(range(n)), {5})
    mo.vstack(
        [
            mo.md(
                "## 5. Канал псує біти\n\n"
                "Поставте галочки на клітинках, які зіпсує канал: спершу одну, а потім для досліду дві чи три."
            ),
            noise_grid,
        ]
    )
    return (noise_grid,)


@app.cell(hide_code=True)
def _(n, noise_grid, sent):
    flipped = {position for position in range(n) if noise_grid.value[f"b{position}"]}
    received = flip(sent, flipped)
    _ones = " ⊕ ".join(str(position) for position, bit in enumerate(received) if bit) or "—"
    mo.vstack(
        [
            mo.md(
                "## 6. Одержувач перевіряє парність\n\n"
                "Червона рамка — клітинки, зіпсовані в каналі; одержувач цього не бачить."
            ),
            mo.hstack(
                [
                    word_grid(received, hit=flipped),
                    mo.vstack(
                        [
                            mo.Html(checks_table(received)),
                            mo.md("Результати перевірок p (старша зліва) — двійкова **адреса**:"),
                            mo.Html(syndrome_html(received)),
                            mo.md(
                                f"Те саме дає XOR номерів клітинок з одиницями: `{_ones}` = **{ones_xor(received)}**."
                            ),
                        ],
                        gap=1.5,
                    ),
                ],
                justify="start",
                align="center",
                gap=3,
                wrap=True,
            ),
        ]
    )
    return (received,)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Навіщо клітинка 0

    Адреса вказує на клітинку, але не каже, скільки помилок було.
    Дві помилки теж дають адресу, тільки хибну.
    Тут допомагає загальна парність p0: одна помилка завжди перевертає її, а дві повертають на місце.

    | Адреса (групи) | Загальна парність p0 | Висновок |
    | - | - | - |
    | 0 | парна | помилок немає |
    | ≠ 0 | непарна | одна помилка в клітинці за адресою: виправляємо |
    | 0 | непарна | помилка в самій клітинці 0: виправляємо її |
    | ≠ 0 | парна | **дві помилки**: виявили, але виправити не можна |

    Тож код виправляє одну помилку й виявляє дві.
    """)


@app.cell(hide_code=True)
def _(received, sent):
    kind = diagnose(received)
    repaired = repair(received)
    _restored = data_bits(repaired) == data_bits(sent)
    _address = ones_xor(received)
    if kind == "double":
        _verdict = badge(
            "warn",
            "Виявлено дві помилки: адреса є, але загальна парність парна. "
            "Виправити не можна, дані треба передати знову",
        )
    elif not _restored:
        _verdict = badge("bad", "Помилок забагато: код виправив не те або нічого не помітив, і дані зіпсовано")
    elif kind == "none":
        _verdict = badge("ok", "Помилок немає: усі перевірки пройшли")
    elif kind == "overall":
        _verdict = badge(
            "ok", "Помилка була в самій клітинці 0: групи в порядку, а загальна парність порушена. Дані не постраждали"
        )
    else:
        _verdict = badge("ok", f"Помилку в клітинці {_address} знайдено й виправлено: дані відновлено")
    mo.vstack(
        [
            mo.md(
                "## 7. Виправлення\n\n"
                "Одержувач перевертає клітинку за адресою й читає дані з клітинок, що не є бітами парності:"
            ),
            word_grid(repaired),
            _verdict,
        ]
    )


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Скільки це коштує

    $r$ бітів парності дають $2^r$ адрес, тому вистачає на таблицю з $2^r$ клітинок.
    Мінус клітинка 0 і $r$ клітинок парності: решта — дані.

    | Таблиця | Клітинок | Бітів парності $r$ | Даних |
    | - | - | - | - |
    | 2 × 4 | 8 | 3 | 4 |
    | 4 × 4 | 16 | 4 | 11 |
    | 8 × 8 | 64 | 6 | 57 |
    | 16 × 16 | 256 | 8 | 247 |

    Накладні витрати швидко падають: у таблиці 8 × 8 лише 7 бітів із 64 не несуть даних.
    Код повторення ×3 для тих самих 57 бітів потребував би 171.

    ## Спробуйте самі

    1. Зіпсуйте по черзі кожну клітинку: чи завжди адреса збігається з її номером?
    2. Зіпсуйте біт парності (1, 2, 4 або 8): чи знаходить код таку помилку?
    3. Зіпсуйте клітинку 0: що показують групи, а що загальна парність?
    4. Зіпсуйте дві клітинки: що відповідає код і чому виправити не вдається?
    5. Зіпсуйте три клітинки: чому код тепер помиляється?
    6. Перемкніть таблицю на 2 × 4 і порівняйте з кодом (7, 4) із лекції: це перші вісім клітинок.
    """)


if __name__ == "__main__":
    app.run()
