# Copyright (C) 2026 SGo-Go. All rights reserved.
"""Interactive Caesar cipher with a cipher wheel, brute-force decryption, and a visual Enigma section."""

import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")

with app.setup(hide_code=True):
    import math
    from typing import NamedTuple

    import marimo as mo

    ALPHABETS = {
        "Українська": "АБВГҐДЕЄЖЗИІЇЙКЛМНОПРСТУФХЦЧШЩЬЮЯ",
        "English": "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    }
    LATIN = ALPHABETS["English"]
    ROTORS = {
        "I": ("EKMFLGDQVZNTOWYHXUSPAIBRCJ", "Q"),
        "II": ("AJDKSIRUXBLHWTMCQGZNPYFVOE", "E"),
        "III": ("BDFHJLCPRTXVZNYEIWGAKMUSQO", "V"),
    }
    REFLECTOR = "YRUHQSLDPXNGOKMIEBFZCWVJAT"
    RAILS = (130, 250, 370, 490, 610)
    TOP, STEP = 64, 14
    FORWARD, BACKWARD, REFLECT, PLUG = "#1565c0", "#ef6c00", "#37474f", "#00838f"

    class Trace(NamedTuple):
        """One key press: the rotor windows after stepping and the contact used at each of ten stages."""

        positions: tuple[int, int, int]
        path: list[int]


@app.cell(hide_code=True)
def _():
    mo.md("""
    # Шифр Цезаря

    **Завдання**: розшифрувати `КЧЕЗИСДДШЬСУЦСДДРДСЗОЕФЕЦДЯУЮУЄЕЖСГЮЗР`.

    Кожна літера замінюється літерою, що стоїть на кілька позицій далі в алфавіті.
    Після останньої літери рахунок продовжується з початку, як на циферблаті.
    Перед шифруванням або розшифруванням залишаються лише літери вибраного алфавіту у верхньому регістрі.
    """)


@app.function(hide_code=True)
def caesar(text: str, shift: int, alphabet: str) -> str:
    """Keep selected-alphabet letters, uppercase them, and apply the shift."""
    size = len(alphabet)
    result = []
    for char in text.upper():
        if char in alphabet:
            shifted = alphabet[(alphabet.index(char) + shift) % size]
            result.append(shifted)
    return "".join(result)


@app.cell(hide_code=True)
def _():
    language = mo.ui.dropdown(options=ALPHABETS, value="Українська", label="Алфавіт")
    mode = mo.ui.radio(options={"Зашифрувати": 1, "Розшифрувати": -1}, value="Зашифрувати", label="Дія")
    mo.hstack([language, mode], justify="start", gap=2)
    return language, mode


@app.cell(hide_code=True)
def _(language):
    default_text = "Почнемо шифрувати" if language.selected_key == "Українська" else "Let's start encrypting"
    shift = mo.ui.slider(0, len(language.value) - 1, value=3, label="Зсув", show_value=True)
    message = mo.ui.text_area(value=caesar(default_text, 0, language.value), label="Текст", full_width=True)
    mo.vstack([shift, message])
    return message, shift


@app.cell(hide_code=True)
def _(language, message, mode, shift):
    result = caesar(message.value, mode.value * shift.value, language.value)
    mo.md(f"""
    **Результат:**

    ```text
    {result}
    ```
    """)
    return (result,)


@app.cell(hide_code=True)
def _(language, message, shift):
    used_letters = set(caesar(message.value, 0, language.value))
    mo.vstack(
        [
            mo.md("## Шифрувальний круг"),
            mo.md("Зовнішнє кільце — звичайні літери, внутрішнє — їхні заміни. Літери з тексту виділено."),
            show_caesar_wheel(language.value, shift.value, used_letters),
        ]
    )


@app.cell(hide_code=True)
def _(language, shift):
    alphabet = language.value
    shifted = alphabet[shift.value :] + alphabet[: shift.value]
    cell = "padding:2px 5px;text-align:center;font-family:monospace;border:1px solid #cfd8dc"
    rows = "".join(
        f"<tr><th style='{cell}'>{label}</th>"
        + "".join(f"<td style='{cell}'>{char}</td>" for char in letters)
        + "</tr>"
        for label, letters in (("Відкритий", alphabet), ("Шифр", shifted))
    )
    mo.vstack(
        [
            mo.md("## Таблиця заміни"),
            mo.Html(f"<div style='overflow-x:auto'><table style='border-collapse:collapse'>{rows}</table></div>"),
        ]
    )


@app.cell(hide_code=True)
def _(language, result):
    mo.vstack(
        [
            mo.md("""
    ## Злам перебором

    Ключів лише стільки, скільки літер в алфавіті, тож можна просто спробувати всі зсуви.
    Серед варіантів легко помітити осмислений текст.
    """),
            mo.ui.table(
                [
                    {"Зсув": key, "Розшифровка": caesar(result, -key, language.value)}
                    for key in range(len(language.value))
                ],
                selection=None,
                pagination=False,
            ),
        ]
    )


@app.function(hide_code=True)
def caesar_wheel_svg(alphabet: str, offset: int, used: set[str]) -> str:
    """Draw two letter rings: the outer one plain, the inner one shifted by `offset`."""
    size, center = len(alphabet), 210
    parts = [
        f'<svg viewBox="0 0 {2 * center} {2 * center}" width="380" xmlns="http://www.w3.org/2000/svg"'
        ' font-family="DejaVu Sans, sans-serif" text-anchor="middle" dominant-baseline="central">',
        f'<circle cx="{center}" cy="{center}" r="195" fill="#eceff1"/>',
        f'<circle cx="{center}" cy="{center}" r="150" fill="#cfd8dc"/>',
        f'<circle cx="{center}" cy="{center}" r="105" fill="white"/>',
    ]
    for index, letter in enumerate(alphabet):
        angle = 2 * math.pi * index / size - math.pi / 2
        highlight = letter in used
        for radius, char, color in (
            (172, letter, "#c62828" if highlight else "#37474f"),
            (127, alphabet[(index + offset) % size], "#1565c0" if highlight else "#607d8b"),
        ):
            x, y = center + radius * math.cos(angle), center + radius * math.sin(angle)
            weight = "bold" if highlight else "normal"
            parts.append(
                f'<text x="{x:.1f}" y="{y:.1f}" font-size="17" font-weight="{weight}" fill="{color}">{char}</text>'
            )
    parts.append(f'<text x="{center}" y="{center}" font-size="34" fill="#37474f">+{offset}</text>')
    parts.append("</svg>")
    return "".join(parts)


@app.function(hide_code=True)
def show_caesar_wheel(alphabet: str, offset: int, used: set[str]) -> mo.Html:
    """Display the cipher wheel for the selected alphabet and offset."""
    return mo.Html(f'<div style="display:flex;justify-content:center">{caesar_wheel_svg(alphabet, offset, used)}</div>')


@app.function(hide_code=True)
def chips_html(letters: str, alphabet: str) -> str:
    """Show letters as chips whose hue depends on the letter, so repeats and changes are easy to see."""
    return "".join(
        '<span style="display:inline-block;width:26px;margin:2px;padding:3px 0;border-radius:6px;text-align:center;'
        f"background:hsl({360 * alphabet.index(letter) / len(alphabet):.0f} 65% 42%);color:#fff;"
        f'font:700 14px monospace">{letter}</span>'
        for letter in letters
    )


@app.function(hide_code=True)
def rotating_caesar_html(text: str, start: int, alphabet: str, limit: int = 18) -> str:
    """Show a Caesar cipher whose shift grows by one after every letter, as one Enigma rotor does."""
    size = len(alphabet)
    columns = []
    for index, letter in enumerate(text[:limit]):
        current = (start + index) % size
        cipher = alphabet[(alphabet.index(letter) + current) % size]
        columns.append(
            f'<div style="text-align:center;font:12px monospace;opacity:.95">{chips_html(letter, alphabet)}'
            f'<div style="opacity:.7">↓ +{current}</div>{chips_html(cipher, alphabet)}</div>'
        )
    return f'<div style="display:flex;flex-wrap:wrap;gap:2px">{"".join(columns)}</div>'


@app.function(hide_code=True)
def parse_plugboard(text: str) -> dict[str, str] | None:
    """Read pairs such as 'AB CD' into a two-way map; return None if a pair is invalid or a letter repeats."""
    mapping: dict[str, str] = {}
    for pair in text.upper().split():
        valid = len(pair) == 2 and pair[0] != pair[1] and all(char in LATIN for char in pair)
        if not valid or pair[0] in mapping or pair[1] in mapping:
            return None
        mapping[pair[0]] = pair[1]
        mapping[pair[1]] = pair[0]
    return mapping


@app.function(hide_code=True)
def step_rotors(positions: tuple[int, int, int]) -> tuple[int, int, int]:
    """Turn the rotors for one key press, including the middle rotor's double step."""
    left, middle, right = positions
    middle_at_notch = middle == LATIN.index(ROTORS["II"][1])
    right_at_notch = right == LATIN.index(ROTORS["III"][1])
    if middle_at_notch:
        left = (left + 1) % 26
    if middle_at_notch or right_at_notch:
        middle = (middle + 1) % 26
    return left, middle, (right + 1) % 26


@app.function(hide_code=True)
def rotor_forward(rotor: str, offset: int, contact: int) -> int:
    """Send the signal through a rotor from the keyboard side to the reflector side."""
    return (LATIN.index(ROTORS[rotor][0][(contact + offset) % 26]) - offset) % 26


@app.function(hide_code=True)
def rotor_backward(rotor: str, offset: int, contact: int) -> int:
    """Send the signal through a rotor on its way back from the reflector."""
    return (ROTORS[rotor][0].index(LATIN[(contact + offset) % 26]) - offset) % 26


@app.function(hide_code=True)
def signal_path(key: int, positions: tuple[int, int, int], plugboard: dict[str, str]) -> list[int]:
    """Return the contact of the signal at ten stages: key, plugboard, three rotors, reflector, back, and lamp."""
    left, middle, right = positions
    plug = {LATIN.index(a): LATIN.index(b) for a, b in plugboard.items()}
    entered = plug.get(key, key)
    after_right = rotor_forward("III", right, entered)
    after_middle = rotor_forward("II", middle, after_right)
    after_left = rotor_forward("I", left, after_middle)
    reflected = LATIN.index(REFLECTOR[after_left])
    back_left = rotor_backward("I", left, reflected)
    back_middle = rotor_backward("II", middle, back_left)
    back_right = rotor_backward("III", right, back_middle)
    lamp = plug.get(back_right, back_right)
    return [key, entered, after_right, after_middle, after_left, reflected, back_left, back_middle, back_right, lamp]


@app.function(hide_code=True)
def enigma_encrypt(text: str, start: tuple[int, int, int], plugboard: dict[str, str]) -> list[Trace]:
    """Type the Latin letters of the text; the same call with the same settings also decrypts."""
    positions = start
    traces = []
    for char in text.upper():
        if char in LATIN:
            positions = step_rotors(positions)
            traces.append(Trace(positions, signal_path(LATIN.index(char), positions, plugboard)))
    return traces


@app.function(hide_code=True)
def lamps(traces: list[Trace]) -> str:
    """Read the lit lamps as text."""
    return "".join(LATIN[trace.path[-1]] for trace in traces)


@app.function(hide_code=True)
def rail_y(contact: int) -> int:
    """Return the vertical position of a contact in the diagram."""
    return TOP + STEP * contact


@app.function(hide_code=True)
def enigma_svg(trace: Trace, plugboard: dict[str, str]) -> str:
    """Draw three rotors with their wires, the reflector, the plugboard, and the path of one signal."""
    path = trace.path
    plug = {LATIN.index(a): LATIN.index(b) for a, b in plugboard.items()}
    bottom = rail_y(25) + 12
    parts = []
    for index, (name, offset) in enumerate(zip(ROTORS, trace.positions, strict=True)):
        left_x, right_x = RAILS[index], RAILS[index + 1]
        middle_x = (left_x + right_x) / 2
        wires = "".join(
            f"M{right_x},{rail_y(contact)}L{left_x},{rail_y(rotor_forward(name, offset, contact))}"
            for contact in range(26)
        )
        parts.append(
            f'<rect x="{left_x}" y="{TOP - 12}" width="{right_x - left_x}" height="{bottom - TOP + 12}" '
            'fill="#f4f6f8" stroke="#cfd8dc"/>'
            f'<path d="{wires}" stroke="#9aa5b1" stroke-opacity=".45" fill="none"/>'
            f'<text x="{middle_x}" y="16" text-anchor="middle" font-size="13" fill="#546e7a">ротор {name}</text>'
            f'<rect x="{middle_x - 16}" y="22" width="32" height="26" rx="6" fill="#fff" stroke="#37474f" '
            'stroke-width="2"/>'
            f'<text x="{middle_x}" y="36" text-anchor="middle" dominant-baseline="central" font-size="18" '
            f'font-weight="700" fill="#263238">{LATIN[offset]}</text>'
        )
    for contact in range(26):
        partner = plug.get(contact, contact)
        plugged = partner != contact
        parts.append(
            f'<line x1="{RAILS[4]}" y1="{rail_y(contact)}" x2="{RAILS[3]}" y2="{rail_y(partner)}" '
            f'stroke="{PLUG if plugged else "#9aa5b1"}" stroke-width="{2 if plugged else 1}" '
            f'stroke-opacity="{0.9 if plugged else 0.35}"/>'
        )
        other = LATIN.index(REFLECTOR[contact])
        if contact < other:
            bulge = 18 + abs(rail_y(other) - rail_y(contact)) * 0.22
            parts.append(
                f'<path d="M{RAILS[0]},{rail_y(contact)}C{RAILS[0] - bulge},{rail_y(contact)} '
                f'{RAILS[0] - bulge},{rail_y(other)} {RAILS[0]},{rail_y(other)}" stroke="#9aa5b1" '
                'stroke-opacity=".6" fill="none"/>'
            )
    parts.append(
        f'<text x="{RAILS[0] - 45}" y="16" text-anchor="middle" font-size="13" fill="#546e7a">рефлектор</text>'
        f'<text x="{(RAILS[3] + RAILS[4]) / 2}" y="16" text-anchor="middle" font-size="13" '
        f'fill="{PLUG}">комутатор</text>'
    )
    parts.extend(
        f'<circle cx="{rail}" cy="{rail_y(contact)}" r="2.2" fill="#78909c"/>'
        for rail in RAILS
        for contact in range(26)
    )
    parts.extend(
        f'<text x="{RAILS[4] + 14}" y="{rail_y(contact) + 3.5}" font-size="10" fill="#78909c">{LATIN[contact]}</text>'
        for contact in range(26)
        if contact not in (path[0], path[-1])
    )
    stage_rails = (4, 3, 2, 1, 0, 0, 1, 2, 3, 4)
    colors = (FORWARD,) * 4 + (REFLECT,) + (BACKWARD,) * 4
    for index in range(9):
        x_from, x_to = RAILS[stage_rails[index]], RAILS[stage_rails[index + 1]]
        y_from, y_to = rail_y(path[index]), rail_y(path[index + 1])
        if index == 4:
            bulge = 18 + abs(y_to - y_from) * 0.22
            shape = (
                f'<path d="M{x_from},{y_from}C{x_from - bulge},{y_from} {x_from - bulge},{y_to} {x_to},{y_to}" '
                f'stroke="{colors[index]}" stroke-width="3.5" fill="none" stroke-linecap="round"/>'
            )
        else:
            shape = (
                f'<line x1="{x_from}" y1="{y_from}" x2="{x_to}" y2="{y_to}" stroke="{colors[index]}" '
                'stroke-width="3.5" stroke-linecap="round"/>'
            )
        parts.append(shape)
    parts.append(
        f'<circle cx="{RAILS[4]}" cy="{rail_y(path[0])}" r="9" fill="#bbdefb" stroke="{FORWARD}" stroke-width="2.5"/>'
        f'<circle cx="{RAILS[4]}" cy="{rail_y(path[-1])}" r="10" fill="#ffe082" stroke="{BACKWARD}" '
        'stroke-width="2.5"/>'
        f'<text x="{RAILS[4] + 18}" y="{rail_y(path[0]) + 4}" font-size="13" font-weight="700" fill="{FORWARD}">'
        f"клавіша {LATIN[path[0]]}</text>"
        f'<text x="{RAILS[4] + 18}" y="{rail_y(path[-1]) + 4}" font-size="13" font-weight="700" fill="{BACKWARD}">'
        f"лампа {LATIN[path[-1]]}</text>"
    )
    for index, (rail, contact) in enumerate(zip(stage_rails, path, strict=True)):
        color = FORWARD if index < 5 else BACKWARD
        parts.append(f'<circle cx="{RAILS[rail]}" cy="{rail_y(contact)}" r="4.5" fill="{color}"/>')
        if rail != 4:
            parts.append(
                f'<text x="{RAILS[rail] + 9}" y="{rail_y(contact) + 4}" font-size="11" font-weight="700" '
                f'fill="{color}" stroke="#fff" stroke-width="3" paint-order="stroke">{LATIN[contact]}</text>'
            )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="720" height="{bottom + 14}" viewBox="0 0 720 {bottom + 14}" '
        'role="img" aria-label="Шлях сигналу через комутатор, три ротори й рефлектор Енігми" '
        f'font-family="DejaVu Sans, sans-serif">{"".join(parts)}</svg>'
    )


@app.cell(hide_code=True)
def _():
    mo.md("""
    ## Енігма: шифр Цезаря, що змінюється щоразу

    **Енігма** — шифрувальна машина Другої світової війни.
    Її головна ідея — шифр Цезаря, у якому зсув змінюється з кожною літерою.

    ### Крок 1. Цезар, що крутиться

    Візьмемо ваш текст і збільшуватимемо зсув на 1 після кожної літери.
    Один ротор Енігми працює схоже, але замість простого зсуву має перемішану підстановку.
    """)


@app.cell(hide_code=True)
def _(language, message, shift):
    plain_letters = caesar(message.value, 0, language.value)
    mo.vstack(
        [
            mo.Html(rotating_caesar_html(plain_letters, shift.value, language.value)),
            mo.md(
                "Однакові літери тексту тепер шифруються по-різному, тож частоти літер більше не видають мову. "
                "Колір літери — її номер в алфавіті."
            ),
        ]
    )


@app.cell(hide_code=True)
def _():
    mo.md("""
    ### Крок 2. Справжня Енігма

    Сигнал від клавіші проходить комутатор, три ротори й рефлектор.
    Потім він **повертається назад** тими самими роторами до лампи.
    Правий ротор повертається після кожної літери, середній і лівий — рідше, як лічильник кілометрів.
    Рефлектор робить шифр симетричним: ті самі налаштування і шифрують, і розшифровують.
    Але літера ніколи не стає сама собою.
    Тут працюють ротори I, II, III і рефлектор B, а текст — латинкою.
    """)


@app.cell(hide_code=True)
def _():
    window_left = mo.ui.dropdown(options=list(LATIN), value="A", label="Лівий ротор")
    window_middle = mo.ui.dropdown(options=list(LATIN), value="A", label="Середній")
    window_right = mo.ui.dropdown(options=list(LATIN), value="A", label="Правий")
    plug_text = mo.ui.text(value="AB CD EF", label="Комутатор (пари літер)")
    enigma_message = mo.ui.text(value="LET US ENCRYPT", label="Повідомлення (латиницею)", full_width=True)
    mo.vstack(
        [
            mo.hstack([window_left, window_middle, window_right, plug_text], justify="start", gap=2, wrap=True),
            enigma_message,
        ]
    )
    return enigma_message, plug_text, window_left, window_middle, window_right


@app.cell(hide_code=True)
def _(enigma_message, plug_text, window_left, window_middle, window_right):
    plugs = parse_plugboard(plug_text.value)
    mo.stop(
        plugs is None,
        mo.callout(
            mo.md("Комутатор: пари з двох різних літер через пробіл, кожна літера лише раз, наприклад `AB CD`."),
            kind="warn",
        ),
    )
    plain = "".join(char for char in enigma_message.value.upper() if char in LATIN)
    mo.stop(len(plain) < 2, mo.callout(mo.md("Введіть щонайменше дві латинські літери."), kind="warn"))
    start_positions = (
        LATIN.index(window_left.value),
        LATIN.index(window_middle.value),
        LATIN.index(window_right.value),
    )
    traces = enigma_encrypt(plain, start_positions, plugs)
    cipher = lamps(traces)
    decrypted = lamps(enigma_encrypt(cipher, start_positions, plugs))
    same_a = lamps(enigma_encrypt("A" * 26, start_positions, plugs))
    mo.vstack(
        [
            mo.md("**Шифротекст** (лампи, що загорілися):"),
            mo.Html(chips_html(cipher, LATIN)),
            mo.callout(
                mo.md(f"Ті самі налаштування розшифровують: `{cipher}` → `{decrypted}`"),
                kind="success" if decrypted == plain else "danger",
            ),
            mo.md("### ... коли тиснути «A» 26 разів"),
            mo.ui.tabs(
                {
                    "Шифр Цезаря": mo.vstack(
                        [mo.md("Шифр Цезаря дає завжди одну літеру:"), mo.Html(chips_html("D" * 26, LATIN))]
                    ),
                    "Енігма": mo.vstack(
                        [
                            mo.md("Енігма щоразу дає іншу, і жодна з них не «A»:"),
                            mo.Html(chips_html(same_a, LATIN)),
                        ]
                    ),
                }
            ),
        ]
    )
    return plain, plugs, traces


@app.cell(hide_code=True)
def _(plain):
    key_number = mo.ui.slider(1, len(plain), value=1, label="Натиснута клавіша №", show_value=True, full_width=True)
    mo.vstack(
        [
            mo.md("### Шлях сигналу\n\nОберіть, яку з натиснутих клавіш показати, і простежте сигнал крок за кроком."),
            key_number,
        ]
    )
    return (key_number,)


@app.cell(hide_code=True)
def _(key_number, plain, plugs, traces):
    trace = traces[key_number.value - 1]
    pressed = plain[key_number.value - 1]
    lit = LATIN[trace.path[-1]]
    window = "".join(LATIN[position] for position in trace.positions)
    mo.vstack(
        [
            mo.md(f"Клавіша **{pressed}**: ротори повернулися в положення `{window}`, загорілася лампа **{lit}**."),
            mo.Html(
                '<div style="background:#fff;border-radius:12px;padding:8px;overflow-x:auto">'
                f"{enigma_svg(trace, plugs)}</div>"
            ),
            mo.Html(
                '<div style="font-size:13px">'
                f'<span style="color:{FORWARD};margin-right:14px">● сигнал до рефлектора</span>'
                f'<span style="color:{REFLECT};margin-right:14px">● відбиття</span>'
                f'<span style="color:{BACKWARD};margin-right:14px">● шлях назад</span>'
                f'<span style="color:{PLUG};margin-right:14px">● дроти комутатора</span>'
                '<span style="color:#78909c">● решта дротів ротора</span></div>'
            ),
        ]
    )


@app.cell(hide_code=True)
def _():
    mo.md("""
    ### Спробуйте самі

    1. Перегляньте клавіші №1, №2, №3 з однаковою літерою (наприклад, `AAA`): як змінюється шлях сигналу?
    2. Введіть багато літер `A`: чи з'являється `A` у шифротексті?
    3. Додайте або приберіть пару на комутаторі: що змінилося в шифротексті й у малюнку?
    4. Скопіюйте шифротекст у поле повідомлення з тими самими налаштуваннями: що вийшло?
    5. Скільки є початкових положень трьох роторів? Чому цього замало для безпеки?
    """)


if __name__ == "__main__":
    app.run()
