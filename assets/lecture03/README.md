# Матеріали лекції 3

Інтерактивні зошити доповнюють [конспект лекції](../../docs/quarto/lectures/03-information.qmd).

## Структура

```text
lecture03/
├── README.md
└── notebooks/
    ├── caesar_cipher.py
    ├── command_entropy.py
    ├── fft_image_compression.py
    ├── hamming_code.py
    ├── huffman_coding.py
    ├── many_time_pad.py
    ├── reed_solomon.py
    └── rsa_playground.py
```

## Інтерактивні зошити

| Зошит | Тема | Відкрити в molab |
| --- | --- | --- |
| [Пісочниця RSA](notebooks/rsa_playground.py) | Пара ключів, шифрування, цифровий підпис, обмін сеансовим ключем і злам малого ключа | [Відкрити](https://molab.marimo.io/github/SGo-Go/cs00/blob/main/assets/lecture03/notebooks/rsa_playground.py/wasm) |
| [Ентропія команд](notebooks/command_entropy.py) | Розподіл ймовірностей, інформація та ентропія чотирьох команд | [Відкрити](https://molab.marimo.io/github/SGo-Go/cs00/blob/main/assets/lecture03/notebooks/command_entropy.py/wasm) |
| [FFT зображення](notebooks/fft_image_compression.py) | Двовимірний спектр, стиснення відкиданням високих частот і відкинута частина | [Відкрити](https://molab.marimo.io/github/SGo-Go/cs00/blob/main/assets/lecture03/notebooks/fft_image_compression.py/wasm) |
| [Код Хемінга](notebooks/hamming_code.py) | Три кола перевірок парності, пошук і виправлення зіпсованого біта, межі коду | [Відкрити](https://molab.marimo.io/github/SGo-Go/cs00/blob/main/assets/lecture03/notebooks/hamming_code.py/wasm) |
| [Код Ріда–Соломона](notebooks/reed_solomon.py) | Многочлен у надмірних точках, втрати та помилки, бюджет додаткових точок | [Відкрити](https://molab.marimo.io/github/SGo-Go/cs00/blob/main/assets/lecture03/notebooks/reed_solomon.py/wasm) |
| [Кодування Гаффмана](notebooks/huffman_coding.py) | Префіксні коди та стискання тексту | [Відкрити](https://molab.marimo.io/github/SGo-Go/cs00/blob/main/assets/lecture03/notebooks/huffman_coding.py/wasm) |
| [Шифр Цезаря](notebooks/caesar_cipher.py) | Зсув, шифрування та розшифрування; розділ про Енігму з шляхом сигналу | [Відкрити](https://molab.marimo.io/github/SGo-Go/cs00/blob/main/assets/lecture03/notebooks/caesar_cipher.py/wasm) |
| [Багаторазове використання потоку ключа](notebooks/many_time_pad.py) | XOR, одноразовий блокнот і витік інформації через повторне використання ключа | [Відкрити](https://molab.marimo.io/github/SGo-Go/cs00/blob/main/assets/lecture03/notebooks/many_time_pad.py/wasm) |

Для локального запуску з кореня репозиторію, наприклад:

```sh
uv run marimo edit assets/lecture03/notebooks/huffman_coding.py
```
