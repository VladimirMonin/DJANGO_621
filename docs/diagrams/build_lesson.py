"""Собрать схемы урока (или всех уроков) и обновить registry.md.

    uv run --with fonttools --with brotli python docs/diagrams/build_lesson.py            # все уроки
    uv run --with fonttools --with brotli python docs/diagrams/build_lesson.py lesson_61  # один урок

Каждый скрипт XX_*.py в папке lesson_NN/ собирает свою схему и прогоняет
проверку finalize.py. Код возврата 1, если хоть одна схема не прошла проверку.
"""
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

wanted = sys.argv[1] if len(sys.argv) > 1 else None
if wanted:
    lessons = [ROOT / wanted]
    if not lessons[0].is_dir():
        raise SystemExit(f"Нет такой папки урока: {lessons[0]}")
else:
    lessons = sorted(
        p for p in ROOT.iterdir() if p.is_dir() and p.name.startswith("lesson_")
    )

failed: list[str] = []
total = 0

for lesson in lessons:
    scripts = sorted(lesson.glob("[0-9][0-9]_*.py"))
    if not scripts:
        continue
    print(f"\n### {lesson.name}")
    sys.path.insert(0, str(lesson))
    try:
        for script in scripts:
            total += 1
            print("==", script.name)
            try:
                runpy.run_path(str(script), run_name="__main__")
            except SystemExit as exc:
                if exc.code:
                    failed.append(f"{lesson.name}/{script.name}")
            except Exception as exc:  # noqa: BLE001
                print(f"ERROR in {script.name}: {exc}")
                failed.append(f"{lesson.name}/{script.name}")
    finally:
        sys.path.remove(str(lesson))

print(f"\nСхем собрано: {total}, провалов: {len(failed)}")
if failed:
    print("Проверь:", ", ".join(failed))

print()
runpy.run_path(str(ROOT / "registry.py"), run_name="__main__")

sys.exit(1 if failed else 0)
