# Copyright (C) 2026 SGo-Go. All rights reserved.
"""Interactive entropy of robot or car commands with mouse-draggable probability bars."""

import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")

with app.setup(hide_code=True):
    import json
    from dataclasses import dataclass
    from html import escape
    from typing import ClassVar, NamedTuple

    import marimo as mo

    class Bar(NamedTuple):
        """One draggable bar: the symbol shown under it, its accessible name, and its color."""

        symbol: str
        name: str
        color: str

    @dataclass(frozen=True)
    class ProbabilityBars:
        """A page with one mouse-draggable bar per outcome and the entropy of their distribution."""

        title: str
        bars: tuple[Bar, ...]
        initial: tuple[float, ...]

        TEMPLATE: ClassVar[str] = r"""<!DOCTYPE html>
    <html lang="uk">
    <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>__TITLE__</title>
    <style>
      :root { color-scheme: light dark; }
      body { margin: 0; padding: 8px; font-family: system-ui, sans-serif; font-size: 15px; }
      svg { display: block; width: 100%; max-width: 480px; margin: 0 auto;
            touch-action: none; user-select: none; }
      .hit { cursor: ns-resize; fill: transparent; }
      .hit:focus { outline: none; stroke: currentColor; stroke-dasharray: 4 3; }
      .summary { text-align: center; margin: 6px 0; }
      .hint { text-align: center; margin: 4px 0; opacity: 0.7; font-size: 13px; }
      .buttons { text-align: center; margin-top: 6px; }
      button { font: inherit; margin: 0 4px; padding: 2px 10px; }
    </style>
    </head>
    <body>
    <svg id="chart" viewBox="0 0 480 290" role="group" aria-label="__TITLE__"
         font-family="system-ui, sans-serif" font-size="14" text-anchor="middle" fill="currentColor"></svg>
    <p class="summary" id="summary"></p>
    <p class="hint">Перетягуйте стовпчики мишею або торкайтеся їх; сума імовірностей лишається 100 %.</p>
    <div class="buttons">
      <button type="button" id="reset"></button>
      <button type="button" id="uniform">Рівномірно</button>
    </div>
    <script>
    "use strict";
    const BARS = __BARS__;
    const INITIAL = __INITIAL__;
    const WIDTH = 480, HEIGHT = 290, BASE = 220, MAX_BAR = 170, LEFT = 20;
    const COLUMN = (WIDTH - 2 * LEFT) / BARS.length, BAR = 0.73 * COLUMN;
    const SVG_NS = "http://www.w3.org/2000/svg";

    let probabilities = INITIAL.slice();

    const decimal = (value, digits) => value.toFixed(digits).replace(".", ",");
    const information = (p) => (p > 0 ? Math.log2(1 / p) : Infinity);
    const entropy = (ps) => ps.reduce((sum, p) => (p > 0 ? sum + p * information(p) : sum), 0);

    function setProbability(index, value) {
      const chosen = Math.min(1, Math.max(0, value));
      const rest = probabilities.reduce((sum, p, j) => (j === index ? sum : sum + p), 0);
      probabilities = probabilities.map((p, j) => {
        if (j === index) return chosen;
        return rest > 0 ? (p * (1 - chosen)) / rest : (1 - chosen) / (BARS.length - 1);
      });
      update();
    }

    function element(name, attributes, parent) {
      const node = document.createElementNS(SVG_NS, name);
      for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, value);
      parent.appendChild(node);
      return node;
    }

    const chart = document.getElementById("chart");
    element("line", { x1: 10, y1: BASE, x2: WIDTH - 10, y2: BASE, stroke: "#78909c" }, chart);

    const columns = BARS.map((bar, index) => {
      const left = LEFT + index * COLUMN;
      const center = left + COLUMN / 2;
      const rect = element("rect", { x: center - BAR / 2, width: BAR, rx: 4, fill: bar.color }, chart);
      const label = element("text", { x: center }, chart);
      element("text", { x: center, y: BASE + 32, "font-size": 30, fill: bar.color }, chart)
        .textContent = bar.symbol;
      const info = element("text", { x: center, y: BASE + 54, "font-size": 12 }, chart);
      const hit = element("rect", {
        class: "hit", x: left, y: 0, width: COLUMN, height: BASE, tabindex: 0, role: "slider",
        "aria-label": bar.name, "aria-valuemin": 0, "aria-valuemax": 100,
      }, chart);

      const fromPointer = (event) => {
        const box = chart.getBoundingClientRect();
        const y = ((event.clientY - box.top) * HEIGHT) / box.height;
        setProbability(index, (BASE - y) / MAX_BAR);
      };
      hit.addEventListener("pointerdown", (event) => {
        hit.setPointerCapture(event.pointerId);
        fromPointer(event);
      });
      hit.addEventListener("pointermove", (event) => {
        if (hit.hasPointerCapture(event.pointerId)) fromPointer(event);
      });
      hit.addEventListener("keydown", (event) => {
        const step = { ArrowUp: 0.01, ArrowRight: 0.01, ArrowDown: -0.01, ArrowLeft: -0.01 }[event.key];
        if (step === undefined) return;
        event.preventDefault();
        setProbability(index, probabilities[index] + step);
      });
      return { rect, label, info, hit };
    });

    function update() {
      columns.forEach(({ rect, label, info, hit }, index) => {
        const p = probabilities[index];
        const height = p * MAX_BAR;
        rect.setAttribute("y", BASE - height);
        rect.setAttribute("height", height);
        label.setAttribute("y", BASE - height - 8);
        label.textContent = `${decimal(100 * p, 1)} %`;
        info.textContent = p > 0 ? `I = ${decimal(information(p), 2)} біт` : "I = ∞";
        hit.setAttribute("aria-valuenow", Math.round(100 * p));
      });
      document.getElementById("summary").textContent =
        `Ентропія H = ${decimal(entropy(probabilities), 3)} біт (максимум ${decimal(Math.log2(BARS.length), 2)})`;
    }

    document.getElementById("reset").textContent = INITIAL.map((p) => Math.round(100 * p)).join(" / ");
    document.getElementById("reset").addEventListener("click", () => {
      probabilities = INITIAL.slice();
      update();
    });
    document.getElementById("uniform").addEventListener("click", () => {
      probabilities = BARS.map(() => 1 / BARS.length);
      update();
    });
    update();
    </script>
    </body>
    </html>"""

        def html(self) -> str:
            """Return the standalone HTML page, which the lecture reuses through the Quarto pre-render hook."""
            data = json.dumps([bar._asdict() for bar in self.bars], ensure_ascii=False).replace("</", "<\\/")
            return (
                self.TEMPLATE.replace("__TITLE__", escape(self.title))
                .replace("__BARS__", data)
                .replace("__INITIAL__", json.dumps(self.initial))
            )

    COMMAND_BARS = ProbabilityBars(
        "Розподіл імовірностей чотирьох команд",
        (
            Bar("↑", "вперед", "#1565c0"),
            Bar("←", "ліворуч", "#2e7d32"),
            Bar("→", "праворуч", "#ef6c00"),
            Bar("↓", "назад", "#6a1b9a"),
        ),
        (0.75, 0.10, 0.10, 0.05),
    )


@app.cell(hide_code=True)
def _():
    mo.md("""
    # Ентропія команд для робота або автомобіля

    Робот отримує одну з чотирьох команд: вперед, ліворуч, праворуч або назад.
    Тягніть стовпчики мишею, щоб змінити, як часто трапляється кожна команда.
    Сума імовірностей завжди дорівнює 100 %, а ентропія оновлюється одразу.
    """)


@app.cell(hide_code=True)
def _():
    mo.iframe(COMMAND_BARS.html(), height="430px")


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## Ентропія

    $$
    H = -\sum_i p_i \log_2 p_i, \qquad I_i = -\log_2 p_i .
    $$

    Під кожним стовпчиком показано інформацію $I$ відповідної команди.
    Найбільше значення $H$ — 2 біти, коли всі чотири команди рівноймовірні.
    """)


@app.cell(hide_code=True)
def _():
    mo.md("""
    ## Спробуйте самі

    1. Натисніть «Рівномірно»: чому ентропія дорівнює 2 бітам?
    2. Перетягніть один стовпчик до 100 %: чому ентропія дорівнює 0?
    3. Зробіть дві команди однаково ймовірними, а решту наблизьте до 0: яка ентропія?
    4. Порівняйте розподіли 75/10/10/5 та 40/30/20/10: який має більшу ентропію і чому?
    5. Яка команда несе найбільше інформації: найчастіша чи найрідкісніша?
    """)


if __name__ == "__main__":
    app.run()
