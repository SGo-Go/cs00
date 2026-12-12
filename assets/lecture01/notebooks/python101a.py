# Copyright (C) 2026 SGo-Go. All rights reserved.
"""Python fundamentals required by the data encoding playground."""

import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")

with app.setup(hide_code=True):
    import unicodedata

    import marimo as mo
    import numpy


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # Основи Python перед кодуванням даних

    Цей зошит охоплює базові конструкції Python, потрібні для наступного зошита з кодування даних.
    Працюйте з клітинками послідовно: змінюйте значення й спостерігайте за результатом.
    """)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Перший вивід на екран

    Функція `print` показує текстове подання результату.
    """)


@app.cell
def _():
    print("Почнімо з Python!")


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Бібліотеки

    **[Бібліотека](https://uk.wikipedia.org/wiki/Бібліотека_підпрограм)** — це набір готових
    інструментів, якими можна скористатися у програмі.
    NumPy допомагає працювати з числами фіксованої розрядності, а `unicodedata` надає відомості про символи Unicode.

    У звичайному Python імпорт виглядає так:

    ```python
    import numpy
    import unicodedata
    ```

    У цьому зошиті ці бібліотеки вже імпортовані у прихованій налаштувальній клітинці.
    Нижче перевіримо версію NumPy та версію таблиці Unicode.
    """)


@app.cell
def _():
    print("NumPy:", numpy.__version__)
    print("Версія таблиці Unicode:", unicodedata.unidata_version)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Змінні, значення й оператори

    **[Значення](https://uk.wikipedia.org/wiki/Значення_(інформатика))** — це конкретні дані, наприклад число `10`.
    **[Змінна](https://uk.wikipedia.org/wiki/Змінна_(програмування))** — це ім'я, якому Python присвоює значення,
    щоб його можна було використати пізніше.

    Один знак `=` — це **[оператор присвоювання](https://uk.wikipedia.org/wiki/Оператор_присвоювання)**:
    Python обчислює вираз праворуч і пов'язує результат з ім'ям ліворуч.
    Два знаки `==` — це **порівняння**: воно перевіряє, чи рівні значення, і повертає `True` або `False`.
    Тому `count = 3` змінює прив'язане до `count` значення, а `count == 3` лише перевіряє його.
    """)


@app.cell
def _():
    count = 3
    print("Значення змінної count:", count)
    print("Чи дорівнює count числу 3?", count == 3)
    count = count + 1
    print("Після присвоєння нового значення:", count)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Арифметичні операції

    Для чисел Python підтримує додавання (`+`), віднімання (`-`), множення (`*`) і ділення (`/`).
    Оператор `**` підносить число до степеня.
    Цілочисельне ділення (`//`) відкидає дробову частину, а остача (`%`) показує залишок від ділення.

    | Операція | Оператор | Приклад |
    | --- | --- | --- |
    | Додавання | `+` | `a + b` |
    | Віднімання | `-` | `a - b` |
    | Множення | `*` | `a * b` |
    | Ділення | `/` | `a / b` |
    | Цілочисельне ділення | `//` | `a // b` |
    | Остача від ділення | `%` | `a % b` |
    | Піднесення до степеня | `**` | `a ** b` |
    """)


@app.cell
def _():
    left_number = 17
    right_number = 5
    print("Додавання:", left_number + right_number)
    print("Віднімання:", left_number - right_number)
    print("Множення:", left_number * right_number)
    print("Ділення:", left_number / right_number)
    print("Цілочисельне ділення:", left_number // right_number)
    print("Остача від ділення:", left_number % right_number)
    print("Піднесення до степеня:", left_number**right_number)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Текстові рядки

    [Рядок](https://uk.wikipedia.org/wiki/Рядок_(програмування)) (`str`) — це послідовність символів у лапках.
    Одинарні та подвійні лапки працюють однаково:

    ```python
    greeting = "Привіт"
    language = 'Python'
    ```
    """)


@app.cell
def _():
    greeting = "Привіт, CS00 student!"
    language = 'Python'  # fmt: skip  # pylint: disable=inconsistent-quotes
    print(greeting)
    print(language)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    Щоб записати лапки всередині тексту, можна вибрати інший вид лапок або використати зворотну скісну риску.
    Символ `\n` означає перехід на новий рядок.
    """)


@app.cell
def _():
    sentence = "Бітів у байті: 8.\nДані мають різні подання."
    print(sentence)
    multiline_text = """Це перший рядок.
    Це другий рядок у тому самому рядковому значенні."""
    print("Багаторядковий рядок:")
    print(multiline_text)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Цикл `for` і функція `range`

    [Цикл `for`](https://uk.wikipedia.org/wiki/For_(цикл)) послідовно бере елементи з послідовності
    й виконує для кожного тіло циклу.
    `range(start, stop, step)` створює послідовність цілих чисел із заданим кроком.
    Початок входить у послідовність, але `stop` не входить: `range(1, 5)` дає `1`, `2`, `3`, `4`.
    """)


@app.cell
def _():
    print("Числа з range(1, 5):")
    for range_value in range(1, 5):
        print(range_value)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    /// attention | Блоки коду та відступи

    Двокрапка після `if`, `for` або `def` позначає початок блока коду.
    Рядки з однаковим відступом належать до блока, а повернення до попереднього рівня завершує його.
    Зазвичай один рівень відступу записують чотирма пробілами.
    ///
    """)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Умови `if` та `else`

    [Умова `if`](https://uk.wikipedia.org/wiki/Умовний_перехід) виконує свій блок, коли перевірка істинна.
    Гілка `else` виконується, коли умова хибна.
    Разом ці гілки утворюють конструкцію `if/else`.
    Відступи визначають, які рядки належать до кожного блоку.
    """)


@app.cell
def _():
    score_example = 72
    if score_example >= 50:
        print("Результат:", score_example, "— умову виконано")
    else:
        print("Результат:", score_example, "— умову не виконано")


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Списки, кортежі, індекси й зрізи

    ### Списки

    **[Список](https://uk.wikipedia.org/wiki/Список_(абстрактний_тип_даних))** (`list`) записують у квадратних дужках,
    наприклад `[1, 0, 1]`.
    Список змінюваний: після створення його елемент можна замінити або додати новий.
    """)


@app.cell
def _():
    list_example = [1, 0, 1]
    list_example[0] = 0
    print("Список після зміни першого елемента:", list_example)
    print("Кількість елементів у списку:", len(list_example))


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    Цикл `for` дає змогу опрацювати елементи списку по черзі.
    """)


@app.cell
def _():
    bit_values = [1, 0, 1, 1, 0, 0, 1, 0]
    print("Список бітів:", bit_values)
    print("По одному біту:")
    for bit in bit_values:
        print(bit)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Кортежі

    **[Кортеж](https://uk.wikipedia.org/wiki/Кортеж)** (`tuple`) записують у круглих дужках, наприклад `(1, 0, 1)`.
    Кортеж незмінюваний: його елементи після створення не можна переприсвоїти.
    Для кортежу з одним елементом потрібна кома: `(1,)`.
    """)


@app.cell
def _():
    bit_labels = ("старший біт", "молодший біт")
    tuple_example = (1, 0, 1)
    print("Кортеж із початковими значеннями:", tuple_example)
    print("Підпис кортежу:", bit_labels[0], "і", bit_labels[1])
    print("Кількість елементів у кортежі:", len(tuple_example))


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ### Індексація та зрізи

    Обидва типи зберігають значення в певному порядку, підтримують індексацію та зрізи.
    [Індексація починається з нуля](https://uk.wikipedia.org/wiki/Нумерація_від_нуля): перший елемент має індекс `0`,
    а `-1` означає останній.
    """)


@app.cell
def _():
    indexed_values = [1, 0, 1, 1, 0, 0, 1, 0]
    print("Перший і останній:", indexed_values[0], indexed_values[-1])


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    Зріз `послідовність[початок:кінець]` бере елементи від початку включно до кінця невключно.
    Ці операції однаково корисні для списків, кортежів і байтових послідовностей.
    """)


@app.cell
def _():
    slice_values = [1, 0, 1, 1, 0, 0, 1, 0]
    print("Перші чотири:", slice_values[:4])


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    /// note | Наступний зошит
    Перейдіть до зошита [Подання даних у Python][data-repr].
    ///

    [data-repr]: https://molab.marimo.io/github/SGo-Go/cs00/blob/main/assets/lecture01/notebooks/data_encoding.py/wasm
    """)


if __name__ == "__main__":
    app.run()
