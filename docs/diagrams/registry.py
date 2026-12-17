"""Реестр схем: обходит lesson_*/ и пересобирает registry.md.

    python docs/diagrams/registry.py

Автоматически вызывается в конце build_lesson.py.
"""
from __future__ import annotations

import datetime
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def scene_info(path: Path) -> dict:
    """Краткая сводка о сцене: элементы, стрелки, габарит, заголовок."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return {
            "elements": 0,
            "arrows": 0,
            "size": "—",
            "title": f"не читается: {exc}",
        }
    elements = [e for e in data.get("elements", []) if not e.get("isDeleted")]
    texts = [e for e in elements if e.get("type") == "text"]
    title = ""
    named = [e for e in texts if e.get("id") in ("title", "main-title")]
    if named:
        source = named
    else:
        top = min((e.get("y", 0) for e in texts), default=0)
        band = [
            e
            for e in texts
            if e.get("y", 0) <= top + 200 and len(e.get("text", "").split("\n")) <= 2
        ]
        band = band or texts

        def headline(el: dict) -> str:
            return el.get("text", "").split("\n")[0]

        source = sorted(
            band, key=lambda e: (-e.get("fontSize", 0), -len(headline(e)))
        )[:1]
    if source:
        title = source[0].get("text", "").split("\n")[0].strip()
    if not elements:
        size = "—"
    else:
        w = max(e["x"] + e["width"] for e in elements) - min(e["x"] for e in elements)
        h = max(e["y"] + e["height"] for e in elements) - min(
            e["y"] for e in elements
        )
        size = f"{w:.0f} × {h:.0f}"
    return {
        "elements": len(elements),
        "arrows": sum(1 for e in elements if e.get("type") == "arrow"),
        "size": size,
        "title": title if len(title) <= 64 else title[:61] + "…",
    }


def collect(root: Path = ROOT) -> dict[str, dict]:
    """Собирает все папки lesson_*/ и их схемы."""
    lessons: dict[str, dict] = {}
    for folder in sorted(
        p for p in root.iterdir() if p.is_dir() and p.name.startswith("lesson_")
    ):
        schemas, sources = [], []
        for path in sorted(folder.glob("*.excalidraw")):
            info = scene_info(path)
            has_script = (folder / f"{path.stem}.py").exists()
            info.update(
                name=path.name,
                stem=path.stem,
                scripted=has_script,
                origin="скрипт" if has_script else "ручная",
            )
            schemas.append(info)
        src_dir = folder / "_source"
        if src_dir.is_dir():
            for path in sorted(src_dir.glob("*.excalidraw")):
                info = scene_info(path)
                info.update(name=path.name)
                sources.append(info)
        lessons[folder.name] = {"schemas": schemas, "sources": sources}
    return lessons


def render(lessons: dict[str, dict], today: str | None = None) -> str:
    today = today or datetime.date.today().isoformat()
    total = sum(len(v["schemas"]) for v in lessons.values())
    scripted = sum(
        1 for v in lessons.values() for s in v["schemas"] if s["scripted"]
    )
    lines = [
        "# Реестр схем `DJANGO_621`",
        "",
        "Обновляется автоматически (`python docs/diagrams/registry.py` "
        "или в конце `build_lesson.py`). Руками не править.",
        "",
        f"Всего схем: **{total}** (скриптом: **{scripted}**, без скрипта: "
        f"**{total - scripted}**). Уроков: **{len(lessons)}**. Дата: {today}.",
        "",
    ]

    if not lessons:
        lines += [
            "Пока не добавлено ни одной папки `lesson_NN/`.",
            "",
            "Как начать:",
            "- скопировать `docs/diagrams/_template/` в `lesson_NN/` и собрать первую схему;",
            "- старые плоские схемы живут в `docs/Диаграммы/` и сюда не считаются.",
            "",
        ]
        return "\n".join(lines)

    for lesson, content in lessons.items():
        lines += [f"## {lesson}", ""]
        if not content["schemas"]:
            lines += ["Схем пока нет.", ""]
        else:
            lines += [
                "| файл | эл. | стрелок | размер, px | источник | о чём |",
                "| --- | ---: | ---: | --- | --- | --- |",
            ]
            for s in content["schemas"]:
                lines.append(
                    f"| `{s['name']}` | {s['elements']} | {s['arrows']} | "
                    f"{s['size']} | {s['origin']} | {s['title']} |"
                )
            lines.append("")
        if content["sources"]:
            lines += [
                "Исходники (`_source/`, не пересобираются):",
                "",
                "| файл | эл. | размер, px | о чём |",
                "| --- | ---: | --- | --- |",
            ]
            for s in content["sources"]:
                lines.append(
                    f"| `_source/{s['name']}` | {s['elements']} | "
                    f"{s['size']} | {s['title']} |"
                )
            lines.append("")

    return "\n".join(lines)


def write(root: Path = ROOT, quiet: bool = False) -> str:
    lessons = collect(root)
    text = render(lessons)
    (root / "registry.md").write_text(text, encoding="utf-8", newline="\n")
    if not quiet:
        total = sum(len(v["schemas"]) for v in lessons.values())
        print(f"registry.md: {total} схем в {len(lessons)} уроках")
    return text


if __name__ == "__main__":
    write()
    sys.exit(0)
