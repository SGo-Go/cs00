# Copyright (C) 2026 SGo-Go. All rights reserved.
# /// script
# requires-python = ">=3.12"
# dependencies = ["marimo>=0.25.2"]
# ///
"""Play with toy RSA: keys, encryption, digital signatures, hybrid key exchange, and why short keys break."""

import marimo

__generated_with = "0.26.1"
app = marimo.App(width="full")

with app.setup(hide_code=True):
    import hashlib
    from html import escape
    from math import gcd, isqrt, log10
    from typing import NamedTuple

    import marimo as mo

    PRIMES = (
        17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113,
        127, 131, 137, 139, 149, 151, 157, 163, 167, 173, 179, 181, 191, 193, 197, 199, 211, 223, 227, 229,
        233, 239, 241, 251,
    )  # fmt: skip
    EXPONENTS = (3, 5, 7, 11, 13, 17, 19, 23, 65537)
    PUBLIC = "#1565c0"
    PRIVATE = "#b3402f"
    GOOD = "#2e7d32"

    class KeyPair(NamedTuple):
        """A toy RSA key pair: the public key is (n, e), the private key is d."""

        p: int
        q: int
        n: int
        phi: int
        e: int
        d: int


@app.function(hide_code=True)
def valid_exponents(phi: int) -> list[int]:
    """Return the public exponents that are smaller than phi and coprime to it."""
    return [e for e in EXPONENTS if e < phi and gcd(e, phi) == 1]


@app.function(hide_code=True)
def make_keypair(p: int, q: int, e: int) -> KeyPair:
    """Build the key pair for distinct primes p and q and a valid exponent e."""
    phi = (p - 1) * (q - 1)
    return KeyPair(p, q, p * q, phi, e, pow(e, -1, phi))


@app.function(hide_code=True)
def encrypt_bytes(data: bytes, n: int, e: int) -> list[int]:
    """Encrypt every byte separately; n is always larger than 255."""
    return [pow(byte, e, n) for byte in data]


@app.function(hide_code=True)
def decrypt_blocks(blocks: list[int], n: int, d: int) -> bytes:
    """Decrypt blocks; a wrong key gives bytes that look random."""
    return bytes(pow(block, d, n) % 256 for block in blocks)


@app.function(hide_code=True)
def digest(message: str, n: int) -> int:
    """Return the SHA-256 hash of the message reduced modulo n, so that it fits the toy key."""
    return int.from_bytes(hashlib.sha256(message.encode("utf-8")).digest(), "big") % n


@app.function(hide_code=True)
def text_of(data: bytes) -> str:
    """Show bytes as text, marking invalid UTF-8 with replacement characters."""
    return data.decode("utf-8", errors="replace")


@app.function(hide_code=True)
def chips(values: list[int], color: str, limit: int = 18) -> str:
    """Show numbers as colored chips and abbreviate long lists."""
    shown = "".join(
        f'<span style="display:inline-block;margin:2px;padding:3px 8px;border-radius:999px;background:{color}22;'
        f'border:1px solid {color};color:{color};font:13px monospace">{value}</span>'
        for value in values[:limit]
    )
    more = f'<span style="opacity:.6"> … ще {len(values) - limit}</span>' if len(values) > limit else ""
    return f"<div>{shown}{more}</div>"


@app.function(hide_code=True)
def key_card(title: str, formula: str, color: str, note: str) -> str:
    """Draw a key card with a key icon."""
    icon = (
        f'<svg width="40" height="40" viewBox="0 0 34 34"><circle cx="10" cy="17" r="7" fill="none" '
        f'stroke="{color}" stroke-width="3"/><path d="M17 17h14M26 17v6M31 17v5" stroke="{color}" '
        'stroke-width="3" fill="none" stroke-linecap="round"/></svg>'
    )
    return (
        f'<div style="flex:1;min-width:240px;padding:14px 18px;border-radius:14px;border:2px solid {color};'
        f'background:{color}14"><div style="display:flex;align-items:center;gap:10px">{icon}'
        f'<b style="font-size:18px;color:{color}">{escape(title)}</b></div>'
        f'<div style="margin:10px 0;font:20px monospace">{formula}</div>'
        f'<div style="opacity:.75;font-size:14px">{escape(note)}</div></div>'
    )


@app.function(hide_code=True)
def badge(ok: bool, good: str, bad: str) -> mo.Html:
    """Show a green check or a red cross with a message."""
    color, mark, text = (GOOD, "✓", good) if ok else (PRIVATE, "✗", bad)
    return mo.Html(
        f'<div style="display:flex;align-items:center;gap:14px;padding:12px 18px;border-radius:12px;'
        f'background:{color}1f;border:2px solid {color}"><span style="font-size:34px;color:{color}">{mark}</span>'
        f'<b style="color:{color};font-size:16px">{escape(text)}</b></div>'
    )


@app.function(hide_code=True)
def permutation_svg(n: int, e: int, size: int = 360) -> str:
    """Plot x -> x^e mod n: the public key shuffles the numbers 1..n-1 so that no pattern remains."""
    step = max(1, n // 1500)
    dots = "".join(
        f'<circle cx="{40 + x / n * (size - 50):.1f}" cy="{size - 40 - pow(x, e, n) / n * (size - 60):.1f}" r="2.4" '
        f'fill="hsl({300 * x / n:.0f} 75% 50%)"/>'
        for x in range(1, n, step)
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}" '
        'role="img" aria-label="Графік x до x^e за модулем n" '
        'font-family="sans-serif" font-size="12" fill="currentColor">'
        f'<rect x="40" y="20" width="{size - 50}" height="{size - 60}" fill="none" stroke="#9aa5b1"/>'
        f'{dots}<text x="{size / 2}" y="{size - 12}" text-anchor="middle">x — повідомлення</text>'
        f'<text x="12" y="{size / 2}" transform="rotate(-90 12 {size / 2})" text-anchor="middle">'
        "x^e mod n — шифротекст</text></svg>"
    )


@app.function(hide_code=True)
def attack_rows() -> str:
    """Show how many trial divisions are needed to factor n for growing key sizes."""
    rows = []
    for bits in (16, 32, 64, 128, 256, 512, 1024, 2048):
        steps = 2 ** (bits // 2 - 1)
        power = log10(steps)
        seconds = steps / 1e9
        if seconds < 1:
            time = "менше секунди"
        elif seconds < 3.15e7:
            time = f"{seconds / 86400:.1f} діб" if seconds >= 86400 else f"{seconds:.0f} с"
        else:
            time = f"10^{log10(seconds / 3.15e7):.0f} років"
        width = max(2.0, 100 * power / log10(2**1023))
        rows.append(
            f'<tr><td style="padding:4px 10px;font:14px monospace">{bits} біт</td>'
            f'<td style="width:55%"><div style="height:16px;width:{width:.1f}%;border-radius:8px;'
            f'background:linear-gradient(90deg,{GOOD},{PRIVATE})"></div></td>'
            f'<td style="padding:4px 10px;font-size:13px">≈ 10^{power:.0f} кроків · {time}</td></tr>'
        )
    return f'<table style="width:100%;border-collapse:collapse">{"".join(rows)}</table>'


@app.function(hide_code=True)
def factor(n: int) -> tuple[int, int, int]:
    """Factor n by trial division and return both factors and the number of divisions tried."""
    steps = 0
    for candidate in range(3, isqrt(n) + 1, 2):
        steps += 1
        if n % candidate == 0:
            return candidate, n // candidate, steps
    return n, 1, steps


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # RSA: пісочниця

    Тут RSA працює на малих числах, щоб усе було видно.
    Оберіть два прості числа й подивіться, як із них виникають ключі, і що можна робити з парою ключів:
    **шифрувати**, **підписувати**, **домовлятися про ключ** і **ламати** занадто короткі ключі.
    Справжній RSA використовує прості числа в сотні цифр, а не в три.

    ## Алгоритм коротко

    1. **Ключі.** Візьміть прості $p \ne q$ і порахуйте $n = pq$, $\varphi = (p-1)(q-1)$.
       Оберіть $e$ взаємно просте з $\varphi$ і знайдіть $d$, таке що $e \cdot d \equiv 1 \pmod{\varphi}$.
       Відкритий ключ — $(n, e)$, закритий — $d$.
    2. **Шифрування.** $c = m^e \bmod n$ для числа $m < n$.
    3. **Розшифрування.** $m = c^d \bmod n$.
    4. **Підпис.** $s = h^d \bmod n$, де $h$ — хеш повідомлення.
    5. **Перевірка.** $s^e \bmod n = h$ означає, що підпис дійсний.
    6. **Чому це працює.** Відновити $d$ з $(n, e)$ можна, лише розклавши $n$ на $p$ і $q$, а це важко.

    ## Як знайти $e$ і $d$

    - **Показник $e$.** Підійде будь-яке $1 < e < \varphi$, що має $\gcd(e, \varphi) = 1$.
      Часто беруть малі прості, як-от $3$, $17$ або $65537$, бо з ними шифрування швидше.
    - **Показник $d$.** Це обернене до $e$ за модулем $\varphi$: $e \cdot d \equiv 1 \pmod{\varphi}$.
      Його дає розширений алгоритм Евкліда, який записує $1 = e \cdot x + \varphi \cdot y$, тоді $d = x \bmod \varphi$.
      У Python це `pow(e, -1, phi)`.
    - **Приклад.** Для $p = 61$, $q = 53$ маємо $\varphi = 3120$; з $e = 17$ виходить $d = 2753$.
      Перевірка: $17 \cdot 2753 = 46801 = 15 \cdot 3120 + 1$.
    - **Чому $d$ знає лише власник.** Щоб порахувати $d$, потрібне $\varphi$, а для нього — $p$ і $q$.
    """)


@app.cell(hide_code=True)
def _():
    prime_p = mo.ui.dropdown(options={str(prime): prime for prime in PRIMES}, value="61", label="Просте $p$")
    prime_q = mo.ui.dropdown(options={str(prime): prime for prime in PRIMES}, value="53", label="Просте $q$")
    mo.hstack([prime_p, prime_q], justify="start", gap=2)
    return prime_p, prime_q


@app.cell(hide_code=True)
def _(prime_p, prime_q):
    mo.stop(
        prime_p.value == prime_q.value,
        mo.callout(mo.md("Оберіть різні прості числа $p$ і $q$."), kind="warn"),
    )
    phi_value = (prime_p.value - 1) * (prime_q.value - 1)
    choices = valid_exponents(phi_value)
    exponent = mo.ui.dropdown(
        options={str(choice): choice for choice in choices},
        value=str(17 if 17 in choices else choices[0]),
        label="Відкритий показник $e$",
    )
    exponent
    return (exponent,)


@app.cell(hide_code=True)
def _(exponent, prime_p, prime_q):
    keys = make_keypair(prime_p.value, prime_q.value, exponent.value)
    return (keys,)


@app.cell(hide_code=True)
def _():
    message = mo.ui.text(value="Привіт, Боб!", label="Повідомлення Аліси", full_width=True, max_length=60)
    message
    return (message,)


@app.cell(hide_code=True)
def _(message):
    mo.stop(not message.value, mo.callout(mo.md("Введіть непорожнє повідомлення."), kind="warn"))
    received = mo.ui.text(
        value=message.value, label="Що отримав Боб (змініть хоч одну літеру)", full_width=True, max_length=60
    )
    session_key = mo.ui.slider(1, 255, value=42, label="Таємний ключ сеансу $k$", show_value=True, full_width=True)
    return received, session_key


@app.cell(hide_code=True)
def _(keys, message, received, session_key):
    n, e, d = keys.n, keys.e, keys.d
    data = message.value.encode("utf-8")

    keys_tab = mo.vstack(
        [
            mo.md(
                f"$n = p \\cdot q = {keys.p} \\cdot {keys.q} = {n}$, "
                f"$\\varphi = (p-1)(q-1) = {keys.phi}$, $e \\cdot d \\bmod \\varphi = {(e * d) % keys.phi}$."
            ),
            mo.Html(
                '<div style="display:flex;gap:16px;flex-wrap:wrap">'
                + key_card("Відкритий ключ", f"({n}, {e})", PUBLIC, "Його може знати кожен: це замок.")
                + key_card("Закритий ключ", f"d = {d}", PRIVATE, "Його знає лише власник: це ключ від замка.")
                + "</div>"
            ),
            mo.md(
                "Відкритий ключ **перемішує** числа: точка $(x,\\ x^e \\bmod n)$ для кожного $x$. "
                "Закономірності немає, а повернути порядок допомагає лише $d$."
            ),
            mo.Html(f'<div style="max-width:380px">{permutation_svg(n, e)}</div>'),
        ]
    )

    blocks = encrypt_bytes(data, n, e)
    wrong = decrypt_blocks(blocks, n, (d + 2) % keys.phi or 1)
    encrypt_tab = mo.vstack(
        [
            mo.md("**1.** Повідомлення в байтах UTF-8, кожен байт — число від 0 до 255:"),
            mo.Html(chips(list(data), "#6a1b9a")),
            mo.md(f"**2.** Аліса шифрує кожне число відкритим ключем Боба: $c = m^{{{e}}} \\bmod {n}$:"),
            mo.Html(chips(blocks, PUBLIC)),
            mo.md("**3.** Боб розшифровує закритим ключем: $m = c^{d} \\bmod n$."),
            badge(
                text_of(decrypt_blocks(blocks, n, d)) == message.value, text_of(decrypt_blocks(blocks, n, d)), "Помилка"
            ),
            mo.md(
                "**4.** Єва бачить шифротекст і відкритий ключ, але закритого не знає. "
                "З хибним ключем вона отримує сміття:"
            ),
            badge(False, "", text_of(wrong) or "(порожньо)"),
        ]
    )

    hash_value = digest(message.value, n)
    signature = pow(hash_value, d, n)
    recovered = pow(signature, e, n)
    check_hash = digest(received.value, n)
    verified = recovered == check_hash
    sign_tab = mo.vstack(
        [
            mo.md(
                "Підпис — це «шифрування» відбитка **закритим** ключем. Перевіряє кожен **відкритим**. Підписує Аліса:"
            ),
            mo.md(f"хеш повідомлення $h = {hash_value}$, підпис $s = h^{{d}} \\bmod n = {signature}$"),
            received,
            mo.md(
                f"Боб рахує хеш отриманого тексту: ${check_hash}$; відкриває підпис: $s^{{e}} \\bmod n = {recovered}$."
            ),
            badge(
                verified,
                "Підпис дійсний: авторка та сама, текст не змінено",
                "Підпис недійсний: текст змінено або підпис підроблено",
            ),
        ]
    )

    sealed = pow(session_key.value, e, n)
    opened = pow(sealed, d, n)
    stream = bytes(byte ^ session_key.value for byte in data)
    exchange_tab = mo.vstack(
        [
            mo.md(
                "RSA повільний, тому ним передають лише короткий ключ, "
                "а повідомлення шифрують швидким симетричним шифром. "
                "Так працюють HTTPS і TLS. Тут симетричний шифр — XOR з ключем-числом."
            ),
            session_key,
            mo.md(
                f"Аліса шифрує ключ відкритим ключем Боба: $k^{{e}} \\bmod n = {sealed}$; Боб відкриває: ${opened}$."
            ),
            mo.md("Аліса шифрує дані XOR із ключем $k$:"),
            mo.Html(chips(list(stream), PUBLIC)),
            badge(
                bytes(byte ^ opened for byte in stream) == data,
                f"Боб отримав: {message.value}",
                "Ключі не збіглися",
            ),
        ]
    )

    first, second, steps = factor(n)
    eve_d = pow(e, -1, (first - 1) * (second - 1)) if second > 1 else 0
    attack_tab = mo.vstack(
        [
            mo.md(
                "Безпека RSA тримається на тому, що розкласти $n$ на множники важко. "
                "Для малих $n$ це робиться миттєво перебором дільників."
            ),
            mo.md(f"Єва розкладає $n = {n}$ за **{steps}** кроків: ${first} \\cdot {second}$."),
            badge(eve_d == d, f"Єва відновила закритий ключ d = {eve_d}", "Єва не змогла відновити ключ"),
            mo.md("Скільки кроків перебору знадобилося б для ключів різного розміру (мільярд кроків на секунду):"),
            mo.Html(attack_rows()),
            mo.md(
                "Справжні алгоритми розкладу швидші за перебір, тому на практиці беруть ключі RSA від **2048 бітів**."
            ),
        ]
    )

    mo.ui.tabs(
        {
            "Ключі": keys_tab,
            "Шифрування": encrypt_tab,
            "Підпис": sign_tab,
            "Обмін ключем": exchange_tab,
            "Злам": attack_tab,
        }
    )


@app.cell(hide_code=True)
def _():
    mo.md("""
    ## Спробуйте самі

    1. Змініть $p$ і $q$: як змінюються ключі й картинка перемішування?
    2. У вкладці «Підпис» змініть одну літеру в тому, що отримав Боб: що станеться з підписом?
    3. Чому підпис, створений закритим ключем, може перевірити кожен?
    4. Оберіть найменші прості числа й порівняйте кроки зламу з більшими.
    5. Чому RSA в обміні ключем передає лише число $k$, а не все повідомлення?
    """)


if __name__ == "__main__":
    app.run()
