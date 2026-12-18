# Матеріали лекції 1

Інтерактивні зошити доповнюють [конспект лекції](../../docs/quarto/lectures/01-data-encoding.qmd).

## Структура

```text
lecture01/
├── README.md
└── notebooks/
    ├── binary_counter.py
    ├── data_encoding.py
    ├── floating_point.py
    ├── hex_viewer.py
    ├── image_viewer.py
    ├── modular_multiplication.py
    └── python101a.py
```

Зошити зі стиснення та шифрування перенесено до [матеріалів лекції 3](../lecture03/README.md).

Сцени для анімацій розташовані окремо в [cs00.scenes.data_encoding](../../libs/cs00/python/cs00/scenes/data_encoding/).

## Інтерактивні зошити

| Зошит | Тема | Відкрити в molab |
| --- | --- | --- |
| [Основи Python](notebooks/python101a.py) | Змінні, рядки, цикли, умови й колекції; підготовка до зошита з кодування даних | [Відкрити](https://molab.marimo.io/github/SGo-Go/cs00/blob/main/assets/lecture01/notebooks/python101a.py/wasm) |
| [Двійковий лічильник](notebooks/binary_counter.py) | Біти та системи числення | [Відкрити](https://molab.marimo.io/github/SGo-Go/cs00/blob/main/assets/lecture01/notebooks/binary_counter.py/wasm) |
| [Множення за модулем степеня двійки](notebooks/modular_multiplication.py) | Відображення $x$ у $mx \bmod 2^k$ на колі залишків | [Відкрити](https://molab.marimo.io/github/SGo-Go/cs00/blob/main/assets/lecture01/notebooks/modular_multiplication.py/wasm) |
| [Hex-переглядач файлів](notebooks/hex_viewer.py) | Перегляд байтів та ASCII з вибором зміщення й розміру вікна | [Відкрити](https://molab.marimo.io/github/SGo-Go/cs00/blob/main/assets/lecture01/notebooks/hex_viewer.py/wasm) |
| [Пікселі та байти зображення](notebooks/image_viewer.py) | Масштабування, вибір ділянки та hex-байти RGB і відтінків сірого | [Відкрити](https://molab.marimo.io/github/SGo-Go/cs00/blob/main/assets/lecture01/notebooks/image_viewer.py/wasm) |
| [Кодування даних у Python](notebooks/data_encoding.py) | Числа, bytes, ASCII, Unicode, UTF-8 і читання файлів | [Відкрити](https://molab.marimo.io/github/SGo-Go/cs00/blob/main/assets/lecture01/notebooks/data_encoding.py/wasm) |
| [Числа з рухомою комою](notebooks/floating_point.py) | Формати float16/32/64 та похибки | [Відкрити](https://molab.marimo.io/github/SGo-Go/cs00/blob/main/assets/lecture01/notebooks/floating_point.py/wasm) |

Для локального запуску з кореня репозиторію, наприклад:

```sh
uv run marimo edit assets/lecture01/notebooks/binary_counter.py
```

Переглядач зображень використовує Pillow для декодування та масштабування пікселів у Python:

```sh
uv run marimo edit --sandbox assets/lecture01/notebooks/image_viewer.py
```
