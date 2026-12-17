"""Подключение модулей навыка excalidraw-diagrams (patterns, finalize, scene, ...).

Позволяет скриптам в lesson_NN/ не дублировать генератор Excalidraw, а опираться
на установленный навык ~/.agents/skills/excalidraw-diagrams/scripts.
"""
from pathlib import Path
import json
import os
import sys

DEFAULT_SKILL_SCRIPTS = (
    Path.home() / ".agents" / "skills" / "excalidraw-diagrams" / "scripts"
)


def skill_scripts_dir() -> Path:
    """Находит папку scripts/ навыка excalidraw-diagrams."""
    override = os.environ.get("EXCALIDRAW_SKILL_SCRIPTS")
    path = Path(override) if override else DEFAULT_SKILL_SCRIPTS
    if not path.is_dir():
        raise SystemExit(
            f"Не найдены скрипты навыка excalidraw-diagrams: {path}\n"
            "Проверь установку навыка или задай EXCALIDRAW_SKILL_SCRIPTS."
        )
    return path


def load_skill():
    """Добавляет scripts/ навыка в sys.path и возвращает кортеж модулей."""
    scripts = str(skill_scripts_dir())
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    import compose  # type: ignore[import-not-found]
    import finalize  # type: ignore[import-not-found]
    import patterns  # type: ignore[import-not-found]
    import scene  # type: ignore[import-not-found]

    return scene, patterns, compose, finalize


def new_document(background: str = "#ffffff") -> dict:
    """Создаёт пустой документ Excalidraw версии 2."""
    return {
        "type": "excalidraw",
        "version": 2,
        "source": "DJANGO_621/docs/diagrams",
        "elements": [],
        "appState": {
            "gridSize": None,
            "viewBackgroundColor": background,
        },
        "files": {},
    }


def save_scene(
    doc: dict,
    out_path: Path | str,
    *,
    canvas: tuple[float, float] | None = (1856.0, 960.0),
    allow_overlap: tuple[tuple[str, str], ...] = (),
    contain: tuple[tuple[str, str], ...] = (),
) -> Path:
    """Прогоняет финальный гейт навыка (finalize) и сохраняет .excalidraw."""
    _, _, _, finalize_mod = load_skill()
    finalize_mod.finalize(
        doc,
        canvas=canvas,
        allow_overlap=allow_overlap,
        contain=contain,
    )
    target = Path(out_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(doc, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return target
