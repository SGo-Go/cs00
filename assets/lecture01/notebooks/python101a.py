# Copyright (C) 2026 SGo-Go. All rights reserved.
"""Python fundamentals required by the data encoding playground."""

import marimo

__generated_with = "0.25.2"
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
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Бібліотеки та перший вивід

    **Бібліотека** — це набір готових інструментів, якими можна скористатися у програмі.
    NumPy допомагає працювати з числами фіксованої розрядності, а `unicodedata` надає відомості про символи Unicode.

    У звичайному Python імпорт виглядає так:

    ```python
    import numpy
    import unicodedata
    ```

    У цьому зошиті ці бібліотеки вже імпортовані у прихованій налаштувальній клітинці.
    Функція `print` показує текстове подання результату.
    """)
    return


@app.cell
def _():
    print("Почнімо з Python!")
    print("NumPy:", numpy.__version__)
    print("Версія таблиці Unicode:", unicodedata.unidata_version)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Змінні, значення й оператори

    **Значення** — це конкретні дані, наприклад число `10`.
    **Змінна** — це ім'я, якому Python присвоює значення, щоб його можна було використати пізніше.

    Один знак `=` — це **оператор присвоєння**: Python обчислює вираз праворуч і пов'язує результат з ім'ям ліворуч.
    Два знаки `==` — це **порівняння**: воно перевіряє, чи рівні значення, і повертає `True` або `False`.
    Тому `count = 3` змінює прив'язане до `count` значення, а `count == 3` лише перевіряє його.
    """)
    return


@app.cell
def _():
    count = 3
    print("Значення змінної count:", count)
    print("Чи дорівнює count числу 3?", count == 3)
    count = count + 1
    print("Після присвоєння нового значення:", count)
    return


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

    Щоб записати лапки всередині тексту, можна вибрати інший вид лапок або використати зворотну скісну риску.
    Символ `\n` означає перехід на новий рядок.
    """)
    return


@app.cell
def _():
    greeting = "Привіт, Python!"
    sentence = "Бітів у байті: 8.\nДані мають різні подання."
    print(greeting)
    print(sentence)
    multiline_text = """Це перший рядок.
    Це другий рядок у тому самому рядковому значенні."""
    print("Багаторядковий рядок:")
    print(multiline_text)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Цикл `for` і функція `range`

    Цикл `for` послідовно бере елементи з послідовності й виконує для кожного тіло циклу.
    `range(start, stop, step)` створює послідовність цілих чисел із заданим кроком.
    Початок входить у послідовність, але `stop` не входить: `range(1, 5)` дає `1`, `2`, `3`, `4`.
    """)
    return


@app.cell
def _():
    print("Числа з range(1, 5):")
    for range_value in range(1, 5):
        print(range_value)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Умови `if` та `else`

    Умова `if` виконує свій блок, коли перевірка істинна.
    Гілка `else` виконується, коли умова хибна.
    Разом ці гілки утворюють конструкцію `if/else`.
    Відступи визначають, які рядки належать до кожного блоку.
    """)
    return


@app.cell
def _():
    score_example = 72
    if score_example >= 50:
        print("Результат:", score_example, "— умову виконано")
    else:
        print("Результат:", score_example, "— умову не виконано")
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Списки, кортежі, індекси й зрізи

    **Список** (`list`) записують у квадратних дужках, наприклад `[1, 0, 1]`.
    Список змінюваний: після створення його елемент можна замінити або додати новий.
    **Кортеж** (`tuple`) записують у круглих дужках, наприклад `(1, 0, 1)`.
    Кортеж незмінюваний: його елементи після створення не можна переприсвоїти.
    Для кортежу з одним елементом потрібна кома: `(1,)`.

    Обидва типи зберігають значення в певному порядку, підтримують індексацію та зрізи.

    Індексація починається з нуля: перший елемент має індекс `0`, а `-1` означає останній.
    Зріз `послідовність[початок:кінець]` бере елементи від початку включно до кінця невключно.
    Ці операції однаково корисні для списків, кортежів і байтових послідовностей.
    """)
    return


@app.cell
def _():
    list_example = [1, 0, 1]
    tuple_example = (1, 0, 1)
    list_example[0] = 0
    print("Список після зміни першого елемента:", list_example)
    print("Кортеж із початковими значеннями:", tuple_example)

    bit_values = [1, 0, 1, 1, 0, 0, 1, 0]
    bit_labels = ("старший біт", "молодший біт")
    print("Список бітів:", bit_values)
    print("Перший і останній:", bit_values[0], bit_values[-1])
    print("Перші чотири:", bit_values[:4])
    print("Підпис кортежу:", bit_labels[0], "і", bit_labels[1])
    print("Кількість елементів у списку:", len(list_example))
    print("Кількість елементів у кортежі:", len(tuple_example))
    print("По одному біту:")
    for bit in bit_values:
        print(bit)
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    /// note | Наступний зошит
    Перейдіть до зошита [Подання даних у Python][data-repr].
    ///

    [data-repr]: https://molab.marimo.io/github/SGo-Go/cs00/blob/main/assets/lecture01/notebooks/data_encoding.py/wasm
    """)
    return


if __name__ == "__main__":
    app.run()
