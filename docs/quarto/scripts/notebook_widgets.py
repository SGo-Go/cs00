# Copyright (C) 2026 SGo-Go. All rights reserved.
"""Quarto pre-render hook: publish HTML widgets built in marimo notebooks as standalone pages.

A notebook defines its page as an object with an `html()` method in `app.setup`, so it stays self-contained on molab.
The hook runs only the notebook's `app.setup` block, without marimo, and writes the page under `media/`.
The generated pages live under `media/` and are not committed, so the notebook is the only copy to edit.
Only the standard library is used, so the hook works without the project environment.
"""

import ast
from pathlib import Path
from typing import NamedTuple

PROJECT = Path(__file__).resolve().parents[1]
REPOSITORY = PROJECT.parents[1]


class Widget(NamedTuple):
    """A setup object with an `html()` method that returns a complete page, and the file it is published to."""

    notebook: Path
    name: str
    output: Path


WIDGETS = (
    Widget(
        REPOSITORY / "assets/lecture03/notebooks/command_entropy.py",
        "COMMAND_BARS",
        PROJECT / "media/lecture03/entropy-bars.html",
    ),
)


def _app_member(expression: ast.expr) -> str | None:
    """Return `name` for `app.name` and `app.name(...)`, otherwise None."""
    target = expression.func if isinstance(expression, ast.Call) else expression
    if isinstance(target, ast.Attribute) and isinstance(target.value, ast.Name) and target.value.id == "app":
        return target.attr
    return None


def _is_setup(statement: ast.stmt) -> bool:
    """Recognize `with app.setup(...)` blocks."""
    return isinstance(statement, ast.With) and any(
        _app_member(item.context_expr) == "setup" for item in statement.items
    )


def _is_marimo_import(statement: ast.stmt) -> bool:
    """Recognize imports of marimo, which the hook does not need and may not have."""
    if isinstance(statement, ast.Import):
        return any(alias.name.split(".")[0] == "marimo" for alias in statement.names)
    return isinstance(statement, ast.ImportFrom) and (statement.module or "").split(".")[0] == "marimo"


def render_widget(notebook: Path, name: str) -> str:
    """Run the notebook's setup block without marimo and return the page from `name.html()`."""
    tree = ast.parse(notebook.read_text("utf-8"))
    body: list[ast.stmt] = []
    for statement in tree.body:
        if isinstance(statement, ast.With) and _is_setup(statement):
            body.extend(inner for inner in statement.body if not _is_marimo_import(inner))
    namespace: dict[str, object] = {"__name__": notebook.stem}
    exec(compile(ast.Module(body, []), str(notebook), "exec"), namespace)  # pylint: disable=exec-used
    builder = getattr(namespace.get(name), "html", None)
    html = builder() if callable(builder) else None
    if not isinstance(html, str):
        raise ValueError(f"{notebook} setup must define {name} with an html() method returning a string")
    return html.rstrip("\n") + "\n"


def main() -> None:
    """Write every widget page whose content changed."""
    for widget in WIDGETS:
        html = render_widget(widget.notebook, widget.name)
        if not widget.output.exists() or widget.output.read_text("utf-8") != html:
            widget.output.parent.mkdir(parents=True, exist_ok=True)
            widget.output.write_text(html, "utf-8")
            print(f"Widget written: {widget.output.relative_to(PROJECT)} (from {widget.notebook.name})")


if __name__ == "__main__":
    main()
