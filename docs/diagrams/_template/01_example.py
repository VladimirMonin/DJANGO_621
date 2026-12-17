"""Образец схемы на базе навыка excalidraw-diagrams (patterns + finalize).

Как пользоваться:
  1. Скопируй _template/ в lesson_NN/
  2. Переименуй 01_example.py в 01_<тема>.py и обнови OUT
  3. Заполни данные в data.py и поправь build()
  4. Запусти: uv run --with fonttools --with brotli python docs/diagrams/build_lesson.py lesson_NN
"""
import sys
from pathlib import Path

DIAGRAMS_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DIAGRAMS_ROOT))

import data  # noqa: E402
from skill_bridge import load_skill, new_document, save_scene  # noqa: E402

OUT = Path(__file__).resolve().parent / "01_example.excalidraw"


def build() -> tuple[dict, list[tuple[str, str]]]:
    _, patterns, _, _ = load_skill()
    doc = new_document()

    patterns.text(doc, "title", data.LESSON_TITLE, 64, 48, 38, family=9, color="ink")
    patterns.text(
        doc,
        "subtitle",
        "Одна мысль на схему: 3–4 смысловых блока и одна основная цепочка.",
        64,
        104,
        22,
        family=9,
        color="muted",
    )

    contain: list[tuple[str, str]] = []
    card_w, card_h, gap = 500, 170, 90
    y = 220

    prev_id = None
    prev_right = 0
    for idx, (ident, kicker, code_line) in enumerate(data.STEPS):
        x = 64 + idx * (card_w + gap)
        fill = "pale" if idx % 2 == 0 else "sky"
        patterns.card(doc, ident, x, y, card_w, card_h, fill=fill, kicker=kicker)
        code_id = f"{ident}-code"
        patterns.text(
            doc,
            code_id,
            code_line,
            x + 24,
            y + 92,
            20,
            family=3,
            color="green" if idx == 0 else "blue",
            group=ident,
            max_width=card_w - 48,
        )
        contain.extend(
            [
                (f"{ident}-kicker", ident),
                (code_id, ident),
            ]
        )
        if prev_id is not None:
            mid_y = y + card_h / 2
            patterns.arrow(
                doc,
                f"arrow-{idx}",
                prev_id,
                ident,
                [(prev_right + 12, mid_y), (x - 12, mid_y)],
                color="green",
            )
        prev_id = ident
        prev_right = x + card_w

    return doc, contain


if __name__ == "__main__":
    doc, contain = build()
    saved = save_scene(doc, OUT, canvas=(1856, 960), contain=tuple(contain))
    print(f"OK: {saved.name} ({len(doc['elements'])} эл.)")
