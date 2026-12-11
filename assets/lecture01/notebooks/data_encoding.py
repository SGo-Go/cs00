# Copyright (C) 2026 SGo-Go. All rights reserved.
"""Guided playground for Python data encoding basics."""

import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")

with app.setup(hide_code=True):
    import math
    import tempfile
    import unicodedata
    from decimal import Decimal
    from fractions import Fraction
    from pathlib import Path
    from urllib.request import Request, urlopen

    import marimo as mo
    import numpy

    IMAGE_URL = "https://sgo-go.github.io/cs00/media/lecture01/img/binary-counting.png"
    IMAGE_FILE_PATH = Path(tempfile.gettempdir()) / "cs00-tryout-image.png"
    NOTEBOOK_FILE_PATH = Path(__file__).resolve()

    def download_file(url: str, destination: Path) -> str | None:
        """Download a URL to a cached file, returning an error message on failure."""
        if destination.is_file() and destination.stat().st_size > 0:
            return None

        request = Request(url, headers={"User-Agent": "CS00 data encoding playground/1.0"})
        try:
            with urlopen(request, timeout=30) as response:
                contents = response.read()
            destination.write_bytes(contents)
        except OSError as download_error:
            return str(download_error)

        return None

    IMAGE_DOWNLOAD_ERROR = download_file(IMAGE_URL, IMAGE_FILE_PATH)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    /// important | Перед початком роботи (Передумови)

    - Якщо ви **раніше не програмували**, спочатку опрацюйте інтерактивні зошити 1–7 до книжки
        [*Think Python* українською][think-python].
    - Якщо ви вже **програмували, але не на Python**, достатньо спочатку пройти зошит [Основи Python][python101a].

    Це допоможе вам краще зрозуміти кожен рядок коду в цьому зошиті.
    ///

    [think-python]: https://sgo-go.github.io/cs00/assets/downey-2024-think-python-uk/downey-2024-think-python-uk.html
    [python101a]: https://molab.marimo.io/github/SGo-Go/cs00/blob/main/assets/lecture01/notebooks/python101a.py/wasm
    """)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # Як комп'ютер зберігає текст і числа: Подання даних у Python

    Цей зошит досліджує подання чисел, символів і байтів
    із [лекції 1](https://sgo-go.github.io/cs00/lectures/01-data-encoding.html).

    /// details | Робота з файлами
    Усі приклади читання файлів розраховані на запуск із кореня репозиторію.
    Зошит читає файли репозиторію, а завантажене зображення зберігає в системному тимчасовому каталозі.
    ///
    """)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Числa

    ### Числові записи: десятковий, двійковий і шістнадцятковий

    Саме число можна записати різними системами числення.
    У Python префікс `0b` позначає двійковий літерал, а `0x` — шістнадцятковий.
    Звичайний запис без префікса десятковий.

    Наприклад, двійкове `0b1010`, шістнадцяткове `0xA` і десяткове `10` позначають те саме число.
    Функція `int` також уміє перетворити рядок із цифрами на число, якщо передати основу системи числення.
    """)


@app.cell
def _():
    decimal_ten = 10
    binary_ten = 0b1010
    hexadecimal_ten = 0xA
    print(decimal_ten, binary_ten, hexadecimal_ten)
    print(decimal_ten == binary_ten == hexadecimal_ten)
    print(int("1010", 2), int("A", 16))


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    Літерал `2026` задає число у десятковому записі.
    Перший рядок показує десятковий запис, а другий — двійковий без префікса `0b`.
    Третій рядок показує шістнадцятковий запис (великими літерами).
    """)


@app.cell
def _():
    tryout_number = 2026
    print("Десятковий запис:", tryout_number)
    print("Двійковий запис:", format(tryout_number, "b"))
    print("Шістнадцятковий запис:", format(tryout_number, "X"))


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    /// note | Спробуйте змінити число

    Замініть літерали на інші значення та порівняйте результати.
    ///
    """)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Бітова довжина числа

    Метод `bit_length()` повертає кількість бітів, необхідних для представлення числа в двійковій системі.
    """)


@app.cell
def _():
    number = 1_000_000_000
    bits_in_number = number.bit_length()
    print("Число:", number)
    print("Бітів у числі:", bits_in_number)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    /// note | Самоперевірка
    Скількох бітів достатньо, щоб пронумерувати всі атоми у спостережуваному Всесвіті?

    [Число Еддінгтона](https://en.wikipedia.org/wiki/Eddington_number) оцінює кількість протонів
    приблизно як $10^{80}$.
    ///
    """)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Байти: `bytes` і `bytearray`

    Байти — це числа від `0` до `255`.
    Тип `bytes` створює незмінну послідовність байтів; індексування повертає ціле число.
    Тип `bytearray` схожий на `bytes`, але його окремі байти можна змінювати.

    Щоб перетворити текст на байти, рядок кодують, наприклад методом `.encode("utf-8")`.
    Щоб відновити текст, байти декодують методом `.decode("utf-8")`.
    """)


@app.cell
def _():
    ascii_bytes = bytes([0x41, 0x42, 0x43])
    print("bytes:", ascii_bytes)
    print("Перший байт як число:", ascii_bytes[0])
    print("Шістнадцяткові байти:", ascii_bytes.hex(" ").upper())


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Перевірка типів значень

    Функція `type(value)` повертає тип об'єкта.
    Наприклад, число `10` має тип `int`, а текст `"10"` — тип `str`.
    """)


@app.cell
def _():
    type_example_integer = 10
    type_example_text = "10"
    print("Тип числа:", type(type_example_integer).__name__)
    print("Тип рядка:", type(type_example_text).__name__)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    Оператор `+` залежить від типів значень.
    Для чисел він обчислює суму, а для рядків об'єднує текст.
    """)


@app.cell
def _():
    number_sum = 2 + 3
    string_sum = "2" + "3"
    print("Сума чисел:", number_sum)
    print("Об'єднання рядків:", string_sum)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Цілі числа: тип `int` і цілі числа фіксованих типів NumPy

    Python `int` зберігає цілі числа довільної точності: значення обмежене доступною
    пам'яттю, а не фіксованими 8 чи 16 бітами.
    Типи NumPy, наприклад `numpy.int8`, `numpy.uint8`, `numpy.int16` і `numpy.uint16`, мають фіксовану розрядність.

    Беззнакове 8-бітове число лежить у межах від `0` до `255`.
    Знакове 8-бітове число в доповненні до двійки лежить у межах від `-128` до `127`.
    `numpy.iinfo` показує межі конкретного цілого типу.
    """)


@app.cell
def _():
    print("Python int може містити дуже велике ціле:", 2**100)
    integer_types = (
        numpy.int8,
        numpy.uint8,
        numpy.int16,
        numpy.uint16,
        numpy.int32,
        numpy.uint32,
        numpy.int64,
        numpy.uint64,
    )
    for integer_type in integer_types:
        type_limits = numpy.iinfo(integer_type)
        print(integer_type.__name__, "розрядність:", type_limits.bits, "межі:", type_limits.min, "...", type_limits.max)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Доповнення до двійки та `astype`

    У доповненні до двійки від'ємне число займає всі біти свого типу.
    Для 8 бітів значення `-5` має бітовий запис `11111011`.
    Якщо прочитати ті самі вісім бітів як беззнакові, отримаємо `251`.

    `astype` створює масив з іншим типом NumPy.
    У прикладі число `255` після перетворення до 8-бітового знакового типу має бітовий
    запис `11111111`, який у доповненні до двійки означає `-1`.
    Python `int` при цьому не змінюється: зміна виникає через обмежену розрядність цільового типу.
    """)


@app.cell
def _():
    negative_five = numpy.array([-5], dtype=numpy.int8)
    negative_five_bits = negative_five.view(numpy.uint8)[0]
    print("Знакове значення:", negative_five[0])
    print("Ті самі біти як unsigned:", negative_five_bits)
    print("8 бітів:", format(int(negative_five_bits), "08b"))

    source_value = numpy.uint16(0xFF)
    print("Початковий uint16:", source_value)
    print("Після astype(uint8):", source_value.astype(numpy.uint8))
    print("Після astype(int8):", source_value.astype(numpy.int8))


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    /// note | Самоперевірка

    Спробуйте передбачити, які елементи масиву після множення на `32` вийдуть за межі `numpy.int8`.
    Потім запустіть приклад і порівняйте результати з допустимим діапазоном типу.
    ///
    """)


@app.cell
def _():
    numpy.array([1, 2, 3, 4, 5, 6, 8, 9], dtype=numpy.int8) * 32


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    /// details | Розв'язок

    Це типовa ситуація переповнення в NumPy.
    `numpy.int8` зберігає цілі числа від `-128` до `127`.
    Добуток `4 * 32 = 128` перевищує верхню межу типу, тож тут виникає **переповнення** (overflow).
    У результаті 8-бітовий запис `10000000` тлумачиться як `-128` у доповненні до двійки.
    ///
    """)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Відокремте бітовий запис від його тлумачення

    Масив можна подивитися як на той самий набір бітів іншого типу за допомогою `view`.
    `astype` натомість виконує перетворення значень до цільового типу.
    Для байтів `11111111` беззнакове тлумачення — `255`, а знакове тлумачення у доповненні до двійки — `-1`.
    """)


@app.cell
def _():
    raw_byte = numpy.array([0b11111111], dtype=numpy.uint8)
    unsigned_interpretation = raw_byte[0]
    signed_interpretation = raw_byte.view(numpy.int8)[0]
    print("Біти:", format(int(raw_byte[0]), "08b"))
    print("uint8:", unsigned_interpretation)
    print("int8:", signed_interpretation)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Числа з плаваючою комою

    #### Помилка представлення

    `float` зазвичай зберігає двійкове число з 53 значущими бітами.
    Більшість десяткових дробів, зокрема `0.1`, не мають скінченного двійкового запису,
    тож зберігається найближче значення.[^py-tutorialuk-floatingpoint-err]

    [^py-tutorialuk-floatingpoint-err]: Див. [Документація Python: помилка представлення][python-float-docs].
    [python-float-docs]: https://docs.python.org/uk/3.15/tutorial/floatingpoint.html#representation-error
    """)


@app.cell
def _():
    print("0.625 точно:", (0.625).as_integer_ratio())
    print("0.1 у форматі float:", (0.1).as_integer_ratio())


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    Щоб наблизити $1/10$ дробом $J/2^N$, потрібен такий $N$, щоб $J$ мав 53 біти.
    Для $N=56$ частка $2^{56} // 10$ лежить між $2^{52}$ і $2^{53}$.
    """)


@app.cell
def _():
    tenth_power = 56
    tenth_scaled_value = 2**tenth_power
    tenth_quotient, tenth_remainder = divmod(tenth_scaled_value, 10)
    print("Чисельник має 53 біти:", 2**52 <= tenth_quotient < 2**53)
    print("Частка й остача:", tenth_quotient, tenth_remainder)
    return tenth_power, tenth_quotient, tenth_remainder


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    Остача 6 більша за половину дільника 10, тому частку округлюють угору.
    Дріб скорочується на 2 до знаменника $2^{55}$; `as_integer_ratio()` показує те саме збережене значення.
    """)


@app.cell
def _(tenth_power, tenth_quotient, tenth_remainder):
    tenth_rounded_numerator = tenth_quotient + int(2 * tenth_remainder > 10)
    tenth_approximation = Fraction(tenth_rounded_numerator, 2**tenth_power)
    print("Округлений чисельник:", tenth_rounded_numerator)
    print("Наближення:", tenth_approximation)
    print("Точне відношення float:", (0.1).as_integer_ratio())
    print("Збігається:", tenth_approximation == Fraction.from_float(0.1))


@app.cell
def _():
    print("Коротке відображення:", 0.1)
    print("17 знаків після крапки:", format(0.1, ".17f"))
    print("Повне десяткове значення:", Decimal.from_float(0.1))


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    Кожна операція з `float` може округлити результат, тому точна рівність не завжди підходить для порівняння.
    Використовуйте `math.isclose` для наближених значень,
    `Decimal` для десяткової арифметики й `Fraction` для раціональних дробів.
    Створюйте `Decimal` із рядка, щоб зберегти заданий десятковий дріб точно.
    """)


@app.cell
def _():
    float_sum_example = 0.1 + 0.1 + 0.1
    decimal_tenth = Decimal("0.1")
    print("Сума float дорівнює 0.3:", float_sum_example == 0.3)
    print("Сума float близька до 0.3:", math.isclose(float_sum_example, 0.3))
    print("Сума Decimal дорівнює 0.3:", decimal_tenth * 3 == Decimal("0.3"))
    print("Fraction.from_float(0.1):", Fraction.from_float(0.1))
    print("Точний дріб 1/10:", Fraction(1, 10))


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    /// note | Самоперевірка: повторіть виведення для $1/3$

    Знайдіть $N$, щоб частка $2^N // 3$ мала 53 біти.
    За допомогою `divmod` визначте остачу й округліть частку до найближчого цілого.
    Порівняйте отриманий дріб із `(1 / 3).as_integer_ratio()`.
    ///
    """)


@app.cell
def _():
    one_third_float = 1 / 3  # noqa: F841
    one_third_power = 54  # noqa: F841
    # your code


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Робота з символами

    ### Функції `ord`, `chr` і `len` для роботи з символами

    `ord(character)` приймає один символ і повертає його числове значення — кодову точку Unicode.
    Наприклад, `ord("A")` дорівнює 65, а `ord("л")` — значно більше за 127.
    `chr(code_point)` виконує зворотну дію й створює символ за кодовою точкою.
    `len(text)` рахує кількість кодових точок у рядку, а не обов'язково кількість видимих знаків.
    """)


@app.cell
def _():
    sample_word = "Data"
    one_letter = "A"
    ukrainian_letter = "л"
    print("Слово:", sample_word)
    print("ord('A'):", ord(one_letter))
    print("ord('л'):", ord(ukrainian_letter))
    print("chr(65):", chr(65))
    print("Кількість символів у слові:", len(sample_word))


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    /// note | Довжина рядка й видимий символ — не завжди одне й те саме

    Деякі видимі емодзі записані кількома кодовими точками.
    Функція `len` рахує кодові точки окремо, навіть якщо людина сприймає їх як один знак.
    ///
    """)


@app.cell
def _():
    family_emoji = "👨‍👩‍👧‍👦"
    print("Видимий рядок:", family_emoji)
    print("Кількість кодових точок:", len(family_emoji))
    print("Кодові точки:")
    for family_character in family_emoji:
        print(f"U+{ord(family_character):04X}", unicodedata.name(family_character, "без назви"))


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### ASCII: перші 128 кодів

    ASCII — це історична таблиця з 128 кодами: від `0` до `127` включно.
    Вона містить керівні коди, англійські літери, цифри та розділові знаки.
    Коди `0`–`31` і `127` керівні; друковані символи займають `32`–`126`.

    У Python `ord` показує код символу, а `chr` дає змогу побачити друковану частину таблиці.
    """)


@app.cell
def _():
    print("Символ і десятковий код:")
    for ascii_character in "ASCII 2026!":
        print(str(ascii_character), ord(ascii_character))

    print("Друковані ASCII-символи від пробілу до тильди:")
    for code_point in range(32, 127):
        print(chr(code_point), end=" ")
    print()


@app.cell
def _():
    editable_bytes = bytearray(b"ABC")
    editable_bytes[0] = 0x61
    print("Змінений bytearray:", editable_bytes)
    print("Декодований текст:", editable_bytes.decode("ascii"))


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Текст перетворюється на байти

    Метод `.encode` повертає об'єкт `bytes`.
    Кожен елемент цього об'єкта — ціле число від `0` до `255`.
    Порівняйте кількість символів із кількістю байтів: для ASCII-літери вони однакові,
    але для багатьох інших літер байтів більше.
    """)


@app.cell
def _():
    english_text = "A"
    ukrainian_text = "л"
    for sample_text_value in (english_text, ukrainian_text):
        encoded_value = sample_text_value.encode("utf-8")
        print(sample_text_value, "символів:", len(sample_text_value), "байтів:", len(encoded_value))
        print("Байти:", encoded_value, "hex:", encoded_value.hex(" ").upper())
        print("Назад у текст:", encoded_value.decode("utf-8"))


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Unicode: кодові точки символів

    Unicode призначає кодові точки символам різних писемностей, знакам та емодзі.
    Кодову точку записують як `U+` і шістнадцяткове число, наприклад `U+041B` для `Л`.

    Одна видима літера часто відповідає одній кодовій точці, але можливі винятки.
    Наприклад, літера з наголосом може бути однією готовою кодовою точкою або базовою літерою
    разом із комбінованим знаком.
    `unicodedata.name` показує офіційну назву кодової точки, коли вона має назву.
    """)


@app.cell
def _():
    unicode_samples = ("A", "Л", "л", "ґ", "❤️")
    for unicode_sample_value in unicode_samples:
        print("Рядок:", unicode_sample_value)
        for unicode_character in unicode_sample_value:
            print(f"  U+{ord(unicode_character):04X}", unicodedata.name(unicode_character, "без назви"))


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Дослідіть нормалізоване й складене написання

    Два рядки можуть виглядати однаково, але містити різні кодові точки.
    У наступному прикладі перше `é` — одна кодова точка, а друге — `e` та комбінований наголос.
    Погляньте на `len`, `ord` і назви обох послідовностей.
    """)


@app.cell
def _():
    composed_text = "é"
    decomposed_text = "e\u0301"
    for label, normalization_value in (("складена форма", composed_text), ("базова літера + знак", decomposed_text)):
        print(label, repr(normalization_value), "довжина:", len(normalization_value))
        for normalization_character in normalization_value:
            print(
                f"  U+{ord(normalization_character):04X}",
                unicodedata.name(normalization_character, "без назви"),
            )


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### UTF-8: кодування Unicode у байти

    Unicode визначає числові кодові точки; UTF-8 визначає, як записати їх у байтах.
    Кожна Unicode-кодова точка в UTF-8 займає від одного до чотирьох байтів.
    ASCII-сумісність означає, що коди `0`–`127` у UTF-8 мають ті самі значення байтів, що й в ASCII.

    Один видимий знак інколи складається з кількох кодових точок, тому він може займати більше чотирьох байтів загалом.
    """)


@app.cell
def _():
    mixed_text = "Aл"
    mixed_bytes = mixed_text.encode("utf-8")
    print("Текст:", mixed_text)
    print("Кількість кодових точок:", len(mixed_text))
    print("UTF-8 як bytes:", mixed_bytes)
    print("UTF-8 як hex:", mixed_bytes.hex(" ").upper())
    print("Байти як список цілих чисел:", list(mixed_bytes))
    print("Декодування:", mixed_bytes.decode("utf-8"))


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Розберіть байти одного символу циклом

    Ітерація по `bytes` повертає числа, а не рядки.
    Перетворіть кожне число на двоцифровий hex-запис і порівняйте з результатом `.hex()`.
    """)


@app.cell
def _():
    letter_bytes = "л".encode()
    for byte_value in letter_bytes:
        print(byte_value, f"0x{byte_value:02X}")


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Файли
    """)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Шлях до файлу

    **Шлях до файлу** — це адреса файлу у файловій системі.
    Відносний шлях рахується від поточної папки, а абсолютний починається від кореня файлової системи.
    Модуль стандартної бібліотеки `pathlib` представляє шлях об'єктом `Path`.
    Оператор `/` поєднує частини шляху, а метод `.open()` відкриває файл.
    У Marimo `__file__` містить шлях до файлу зошита.
    `Path(__file__).resolve()` перетворює його на повний шлях, який можна відкрити методом `.open()`.
    """)


@app.cell
def _():
    path_experiment = Path(__file__)
    print("Відносний шлях:", path_experiment)
    print("Абсолютний шлях:", path_experiment.resolve())
    print("Назва файлу:", path_experiment.name)
    print("Батьківська папка:", path_experiment.parent)
    print("Чи існує файл:", path_experiment.is_file())


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Читання текстового файлу

    Текстовий файл відкривають у текстовому режимі й указують кодування, зазвичай `utf-8`.
    Метод `read` повертає рядок `str`, а `with` автоматично закриває файл після читання.
    Цей приклад читає початок джерельного коду поточного зошита.
    """)


@app.cell
def _():
    print("Об'єкт шляху:", type(NOTEBOOK_FILE_PATH).__name__)
    print("Шлях до зошита:", NOTEBOOK_FILE_PATH)
    with NOTEBOOK_FILE_PATH.open(encoding="utf-8") as text_file:
        text_preview = text_file.read(240)

    print("Фрагмент джерельного коду цього зошита:")
    print(text_preview)
    print("Тип результату read:", type(text_preview).__name__)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Читання бінарного файлу

    Бінарний файл відкривають у режимі `rb`, тому `read` повертає байти (`bytes`), а не текст.
    Значення байтів тлумачить програма, яка знає формат файлу.
    Під час запуску зошит завантажує зображення порядків величин у тимчасовий каталог.
    Нижче ми прочитаємо перші 16 байтів PNG-файлу та перевіримо його сигнатуру.
    """)


@app.cell
def _():
    mo.stop(
        IMAGE_DOWNLOAD_ERROR is not None or not IMAGE_FILE_PATH.is_file(),
        f"Помилка завантаження зображення: {IMAGE_DOWNLOAD_ERROR}",
    )

    with IMAGE_FILE_PATH.open("rb") as image_file:
        image_header = image_file.read(16)

    print("Перші байти PNG:", image_header)
    print("Ті самі байти в hex:", image_header.hex(" ").upper())
    print("Тип результату read:", type(image_header).__name__)
    print("Сигнатура PNG:", image_header[:8] == b"\x89PNG\r\n\x1a\n")


if __name__ == "__main__":
    app.run()
