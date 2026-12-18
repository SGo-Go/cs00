# Матеріали лекції 3

Інтерактивні зошити доповнюють [конспект лекції](../../docs/quarto/lectures/03-information.qmd).

## Структура

```text
lecture03/
├── README.md
└── notebooks/
    ├── caesar_cipher.py
    ├── huffman_coding.py
    └── many_time_pad.py
```

## Інтерактивні зошити

| Зошит | Тема | Відкрити в molab |
| --- | --- | --- |
| [Кодування Гаффмана](notebooks/huffman_coding.py) | Префіксні коди та стискання тексту | [Відкрити](https://molab.marimo.io/github/SGo-Go/cs00/blob/main/assets/lecture03/notebooks/huffman_coding.py/wasm) |
| [Шифр Цезаря](notebooks/caesar_cipher.py) | Зсув, шифрування та розшифрування | [Відкрити](https://molab.marimo.io/github/SGo-Go/cs00/blob/main/assets/lecture03/notebooks/caesar_cipher.py/wasm) |
| [Багаторазове використання потоку ключа](notebooks/many_time_pad.py) | XOR, одноразовий блокнот і витік інформації через повторне використання ключа | [Відкрити](https://molab.marimo.io/github/SGo-Go/cs00/blob/main/assets/lecture03/notebooks/many_time_pad.py/wasm) |

Для локального запуску з кореня репозиторію, наприклад:

```sh
uv run marimo edit assets/lecture03/notebooks/huffman_coding.py
```
