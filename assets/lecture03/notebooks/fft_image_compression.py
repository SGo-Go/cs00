# Copyright (C) 2026 SGo-Go. All rights reserved.
# /// script
# requires-python = ">=3.12"
# dependencies = ["marimo>=0.25.2", "numpy>=2", "pillow>=12"]
# ///
"""Compress an image by keeping the low spatial frequencies inside a circle of its 2D Fourier spectrum."""

import marimo

__generated_with = "0.26.1"
app = marimo.App(width="full")

with app.setup(hide_code=True):
    import urllib.request
    from io import BytesIO
    from pathlib import Path
    from typing import NamedTuple

    import marimo as mo
    import numpy as np
    from numpy.typing import NDArray
    from PIL import Image, ImageDraw, ImageOps, UnidentifiedImageError

    MAX_SIDE = 512
    DISPLAY_WIDTH = 280
    # Engraving of Joseph Fourier by A. F. B. Geille after J.-L. Boilly, c. 1823 (public domain).
    FOURIER_URL = "https://upload.wikimedia.org/wikipedia/commons/a/aa/Joseph_Fourier.jpg"
    FOURIER_FILE = "joseph_fourier.jpg"
    MAX_DOWNLOAD = 5_000_000

    class DefaultPhoto(NamedTuple):
        """A built-in image with its display name and a warning when the requested image was unavailable."""

        name: str
        image: Image.Image
        warning: str

    class LowPass(NamedTuple):
        """The result of keeping only the frequencies within a radius of the spectrum center."""

        compressed: NDArray[np.float64]
        rejected: NDArray[np.float64]
        spectrum: NDArray[np.complex128]
        distance: NDArray[np.float64]
        mask: NDArray[np.bool_]
        energy_kept: float


@app.function(hide_code=True)
def load_image(contents: bytes) -> Image.Image:
    """Decode an uploaded image as grayscale, applying its orientation and bounding memory use."""
    with Image.open(BytesIO(contents)) as opened:
        if opened.width * opened.height > 16_000_000:
            raise ValueError("Максимальна роздільність — 16 МП.")
        opened.load()
        return ImageOps.exif_transpose(opened).convert("L")


@app.function(hide_code=True)
def sample_image() -> Image.Image:
    """Create a small synthetic grayscale image from horizontal and vertical gradients."""
    sample = Image.new("RGB", (16, 12))
    sample.putdata([(column * 17, row * 23, 128) for row in range(12) for column in range(16)])
    return sample.convert("L")


@app.function(hide_code=True)
def fourier_image() -> Image.Image:
    """Return the portrait of Joseph Fourier, downloading it into the notebook folder on first use."""
    cache = (mo.notebook_dir() or Path.cwd()) / FOURIER_FILE
    if cache.exists():
        return load_image(cache.read_bytes())
    request = urllib.request.Request(FOURIER_URL, headers={"User-Agent": "cs00-course-materials/1.0 (educational)"})
    with urllib.request.urlopen(request, timeout=15) as response:
        contents = response.read(MAX_DOWNLOAD + 1)
    if len(contents) > MAX_DOWNLOAD:
        raise ValueError("Файл занадто великий.")
    image = load_image(contents)
    try:
        cache.write_bytes(contents)
    except OSError:
        pass  # The folder may be read-only; the image is downloaded again next time.
    return image


@app.function(hide_code=True)
def default_photo(choice: str) -> DefaultPhoto:
    """Return the built-in image for a dropdown choice, falling back to the sample when the download fails."""
    if choice == "fourier":
        try:
            return DefaultPhoto("Жозеф Фур'є", fourier_image(), "")
        except (UnidentifiedImageError, OSError, ValueError) as error:
            warning = f"Не вдалося завантажити портрет Фур'є ({error}); показано синтетичний градієнт."
            return DefaultPhoto("Синтетичний градієнт", sample_image(), warning)
    return DefaultPhoto("Синтетичний градієнт", sample_image(), "")


@app.function(hide_code=True)
def square_crop(image: Image.Image) -> Image.Image:
    """Crop the central square and shrink it to at most MAX_SIDE pixels, which keeps the FFT fast."""
    side = min(image.size)
    left, top = (image.width - side) // 2, (image.height - side) // 2
    square = image.crop((left, top, left + side, top + side))
    if side > MAX_SIDE:
        square = square.resize((MAX_SIDE, MAX_SIDE), Image.Resampling.LANCZOS)
    return square


@app.function(hide_code=True)
def low_pass(pixels: NDArray[np.float64], radius: float) -> LowPass:
    """Keep the spectrum coefficients within radius of the zero frequency."""
    size = pixels.shape[0]
    spectrum = np.fft.fftshift(np.fft.fft2(pixels))
    rows, columns = np.ogrid[:size, :size]
    distance = np.hypot(rows - size // 2, columns - size // 2)
    mask = distance <= radius
    kept = spectrum * mask
    compressed = np.fft.ifft2(np.fft.ifftshift(kept)).real
    total = float(np.sum(np.abs(spectrum) ** 2))
    energy_kept = float(np.sum(np.abs(kept) ** 2)) / total if total > 0 else 1.0
    return LowPass(compressed, pixels - compressed, spectrum, distance, mask, energy_kept)


@app.function(hide_code=True)
def to_image(values: NDArray[np.float64]) -> Image.Image:
    """Round and clip float gray values to an 8-bit image."""
    return Image.fromarray(np.clip(np.rint(values), 0, 255).astype(np.uint8))


@app.function(hide_code=True)
def hue_colors(hue: NDArray[np.float64], brightness: NDArray[np.float64]) -> NDArray[np.uint8]:
    """Convert hues and brightnesses, both between 0 and 1, to fully saturated RGB colors."""
    sector = 6.0 * hue
    red = np.clip(np.abs(sector - 3.0) - 1.0, 0.0, 1.0)
    green = np.clip(2.0 - np.abs(sector - 2.0), 0.0, 1.0)
    blue = np.clip(2.0 - np.abs(sector - 4.0), 0.0, 1.0)
    return np.rint(255 * brightness[:, :, np.newaxis] * np.stack([red, green, blue], axis=-1)).astype(np.uint8)


@app.function(hide_code=True)
def spectrum_image(result: LowPass, radius: float) -> Image.Image:
    """Color the spectrum: hue is the distance from the center, brightness is the log amplitude, outside is dimmed."""
    magnitude = np.log1p(np.abs(result.spectrum))
    low, high = (float(value) for value in np.percentile(magnitude, (5, 99.5)))
    levels = np.clip((magnitude - low) / (high - low), 0.0, 1.0) if high > low else np.zeros_like(magnitude)
    hue = 0.8 * result.distance / float(result.distance.max())
    image = Image.fromarray(hue_colors(hue, levels**0.6 * np.where(result.mask, 1.0, 0.55)))
    center = result.mask.shape[0] // 2
    ImageDraw.Draw(image).ellipse(
        (center - radius, center - radius, center + radius, center + radius), outline=(255, 255, 255)
    )
    return image


@app.function(hide_code=True)
def rejected_image(result: LowPass) -> Image.Image:
    """Show the discarded part around gray 128, stretched to use the full range."""
    peak = float(np.abs(result.rejected).max())
    centered = 128 + 127 * result.rejected / peak if peak > 0 else np.full_like(result.rejected, 128.0)
    return to_image(centered)


@app.function(hide_code=True)
def decimal(value: float, digits: int = 1) -> str:
    """Format a number with the Ukrainian decimal comma."""
    return f"{value:.{digits}f}".replace(".", ",")


@app.function(hide_code=True)
def panel(title: str, image: Image.Image) -> mo.Html:
    """Show a titled image, enlarging small images without smoothing their pixels."""
    return mo.vstack(
        [
            mo.md(f"**{title}**"),
            mo.image(image, alt=title, width=DISPLAY_WIDTH, style={"image-rendering": "pixelated"}),
        ]
    )


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # FFT зображення: стиснення відкиданням частот

    Двовимірне перетворення Фур'є розкладає зображення на хвилі.
    **Низькі частоти** задають загальну форму та плавні переходи, а **високі** — різкі межі й дрібні деталі.
    Спектр показано так, що нульова частота (середня яскравість) лежить у центрі.
    Частота зростає з відстанню від центру.
    Колір у спектрі показує частоту: від червоного для низьких до фіолетового для високих.
    Яскравість показує амплітуду хвилі: чим яскравіше, тим більший внесок у зображення.

    Залишимо лише частоти в колі заданого **радіуса** навколо центру.
    Потім повернемося до зображення оберненим перетворенням.
    Відкинуті частоти — це інформація, яку стиснення з втратами не зберігає.
    """)


@app.cell(hide_code=True)
def _():
    upload = mo.ui.file(
        kind="area",
        label="Відкрити або перетягнути власне зображення",
        max_size=100_000_000,
    )
    default_image = mo.ui.dropdown(
        options={"Жозеф Фур'є": "fourier", "Синтетичний градієнт": "sample"},
        value="Жозеф Фур'є",
        label="Зображення без завантаженого файлу",
    )
    mo.vstack([upload, default_image])
    return default_image, upload


@app.cell(hide_code=True)
def _(default_image, upload):
    problem = ""
    warning = ""
    photo = None
    name = ""
    try:
        if upload.value:
            name = upload.value[0].name
            photo = square_crop(load_image(upload.value[0].contents))
        else:
            default = default_photo(default_image.value)
            name, warning = default.name, default.warning
            photo = square_crop(default.image)
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError) as error:
        problem = f"Не вдалося відкрити зображення: {error}"
    mo.stop(photo is None, mo.callout(mo.md(problem), kind="warn"))
    return name, photo, warning


@app.cell(hide_code=True)
def _(photo):
    max_radius = int(np.ceil(photo.width * np.sqrt(2) / 2))
    radius = mo.ui.slider(
        start=0,
        stop=max_radius,
        step=1,
        value=max(1, round(0.15 * max_radius)),
        show_value=True,
        label="Радіус збережених частот",
        full_width=True,
    )
    radius
    return (radius,)


@app.cell(hide_code=True)
def _(photo, radius):
    result = low_pass(np.asarray(photo, dtype=np.float64), float(radius.value))
    return (result,)


@app.cell(hide_code=True)
def _(name, photo, radius, result, warning):
    kept_share = 100 * float(result.mask.mean())
    rms_error = float(np.sqrt(np.mean(result.rejected**2)))
    mo.vstack(
        [
            *([mo.callout(mo.md(warning), kind="warn")] if warning else []),
            mo.md(
                f"{name} · квадрат {photo.width} × {photo.height} пікселів · "
                f"збережено **{decimal(kept_share)} %** частот і **{decimal(100 * result.energy_kept)} %** енергії · "
                f"середньоквадратична помилка **{decimal(rms_error)}** із 255"
            ),
            mo.hstack(
                [
                    panel("Оригінал", photo),
                    panel(
                        "Простір FFT (колір — частота, яскравість — амплітуда, біле коло — радіус)",
                        spectrum_image(result, float(radius.value)),
                    ),
                    panel("Стиснене зображення", to_image(result.compressed)),
                    panel("Відкинута частина (контраст розтягнуто)", rejected_image(result)),
                ],
                justify="start",
                wrap=True,
                gap=1,
            ),
        ]
    )


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Спробуйте самі

    1. Поставте радіус 0: що лишається від зображення?
    2. Збільшуйте радіус: коли стиснене зображення стає схожим на оригінал?
    3. Яка частка частот потрібна, щоб зберегти майже всю енергію?
       Порівняйте гладке зображення й фото з дрібними деталями.
    4. Де в відкинутій частині опиняються різкі межі?
    5. Завантажте власне фото та знайдіть найменший радіус із прийнятною якістю.

    Зображення обрізано до центрального квадрата, а більші за 512 пікселів зменшено, щоб FFT лишалося швидким.
    Колірні зображення перетворюються на відтінки сірого.

    Портрет Жозефа Фур'є: гравюра А. Ф. Б. Жея за малюнком Ж.-Л. Буалі, бл. 1823 р., суспільне достояння
    ([Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Joseph_Fourier.jpg)).
    """)


if __name__ == "__main__":
    app.run()
