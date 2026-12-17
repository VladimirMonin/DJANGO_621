"""Схема 02: select_related('category') — один JOIN вместо N запросов.

Вопрос схемы: почему для категории хватает одного SELECT. Post.category —
ForeignKey, «один объект на той стороне»: Django приклеивает blog_category
через INNER JOIN в тот же запрос, категория приходит вместе с постом.

Код урока: blog/models.py (Post.category), blog/views.py (post_list).
"""
import sys
from pathlib import Path

DIAGRAMS_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DIAGRAMS_ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import data  # noqa: E402
from skill_bridge import load_skill, new_document, save_scene  # noqa: E402

OUT = Path(__file__).resolve().parent / "02_select_related.excalidraw"

CARD_W = 544
CARD_Y = 170
CARD_H = 430
BAND_Y = 640
BAND_H = 124


def build() -> tuple[dict, list[tuple[str, str]]]:
    _, patterns, _, _ = load_skill()
    doc = new_document()
    contain: list[tuple[str, str]] = []

    patterns.text(
        doc,
        "title",
        "select_related('category'): категория приходит с постом",
        64,
        44,
        38,
        family=9,
        color="ink",
    )
    patterns.text(
        doc,
        "subtitle",
        "Post.category — ForeignKey, один объект на той стороне → INNER JOIN в том же SELECT",
        64,
        98,
        21,
        family=9,
        color="muted",
    )

    # 1. Связь ForeignKey
    patterns.card(
        doc,
        "fk",
        64,
        CARD_Y,
        CARD_W,
        CARD_H,
        fill="pale",
        kicker="1. Связь: один объект",
        note="blog/models.py · Post",
    )
    contain.extend([("fk-kicker", "fk"), ("fk-note", "fk")])
    fk_lines = [
        ("fk-l1", "category = models.ForeignKey(", 3, 18, "ink", 112),
        ("fk-l2", "    Category,", 3, 18, "ink", 144),
        ("fk-l3", '    related_name="posts",', 3, 18, "ink", 176),
        ("fk-l4", ")", 3, 18, "ink", 208),
        ("fk-l5", "N постов → 1 категория (ForeignKey)", 9, 20, data.CATEGORY, 252),
        ("fk-l6", "У поста только одна категория —", 9, 18, "ink", 292),
        ("fk-l7", "её можно взять JOIN-ом в том же SELECT.", 9, 18, "ink", 322),
    ]
    for tid, txt, fam, size, color, dy in fk_lines:
        patterns.text(
            doc, tid, txt, 92, CARD_Y + dy, size, family=fam, color=color,
            group="fk", max_width=CARD_W - 56,
        )
        contain.append((tid, "fk"))

    # 2. Запрос во view
    patterns.card(
        doc,
        "query",
        656,
        CARD_Y,
        CARD_W,
        CARD_H,
        fill="sky",
        kicker="2. Запрос во view",
        note="blog/views.py · post_list",
    )
    contain.extend([("query-kicker", "query"), ("query-note", "query")])
    query_lines = [
        ("query-l1", "posts = (", 3, 18, "ink", 112),
        ("query-l2", "    Post.objects.filter(", 3, 18, "ink", 144),
        ("query-l3", '        status="published")', 3, 18, "ink", 176),
        ("query-l4", '    .select_related("category")', 3, 18, data.CATEGORY, 208),
        ("query-l5", '    .order_by("-id")', 3, 18, "ink", 240),
        ("query-l6", ")", 3, 18, "ink", 272),
        ("query-l7", "category — имя поля-связи в модели Post", 9, 17, "muted", 316),
    ]
    for tid, txt, fam, size, color, dy in query_lines:
        patterns.text(
            doc, tid, txt, 684, CARD_Y + dy, size, family=fam, color=color,
            group="query", max_width=CARD_W - 56,
        )
        contain.append((tid, "query"))

    # 3. Что делает SQL
    patterns.card(
        doc,
        "sql",
        1248,
        CARD_Y,
        CARD_W,
        CARD_H,
        fill="pale",
        kicker="3. Что делает SQL",
        note="один SELECT вместо 1 + N",
    )
    contain.extend([("sql-kicker", "sql"), ("sql-note", "sql")])
    sql_lines = [
        ("sql-l1", "SELECT blog_post.*, blog_category.*", 3, 17, "ink", 112),
        ("sql-l2", "FROM blog_post", 3, 17, "ink", 140),
        ("sql-l3", "INNER JOIN blog_category", 3, 17, data.CATEGORY, 168),
        ("sql-l4", "  ON blog_post.category_id =", 3, 17, "ink", 196),
        ("sql-l5", "     blog_category.id", 3, 17, "ink", 224),
        ("sql-l6", "WHERE status = 'published'", 3, 17, "ink", 252),
        ("sql-l7", "ORDER BY id DESC LIMIT 5", 3, 17, "ink", 280),
        ("sql-l8", "Категория уже в строке результата —", 9, 17, "ink", 330),
        ("sql-l9", "второго запроса за ней нет.", 9, 17, "ink", 358),
    ]
    for tid, txt, fam, size, color, dy in sql_lines:
        patterns.text(
            doc, tid, txt, 1276, CARD_Y + dy, size, family=fam, color=color,
            group="sql", max_width=CARD_W - 56,
        )
        contain.append((tid, "sql"))

    mid_y = CARD_Y + CARD_H / 2
    patterns.arrow(doc, "arrow-1", "fk", "query", [(620, mid_y), (644, mid_y)])
    patterns.arrow(doc, "arrow-2", "query", "sql", [(1212, mid_y), (1236, mid_y)])

    # Итоговая полоса
    patterns.card(
        doc,
        "band",
        64,
        BAND_Y,
        1728,
        BAND_H,
        fill="sky",
        kicker="SQL-запросов: 1 вместо 1 + N",
    )
    contain.append(("band-kicker", "band"))
    patterns.text(
        doc,
        "band-text",
        "Было: 1 SELECT постов + 5 SELECT категорий (по одному на карточку). "
        "Стало: 1 SELECT с INNER JOIN — категория в той же строке результата.",
        92,
        BAND_Y + 68,
        20,
        family=9,
        color="ink",
        group="band",
        max_width=1672,
    )
    contain.append(("band-text", "band"))

    return doc, contain


if __name__ == "__main__":
    doc, contain = build()
    saved = save_scene(doc, OUT, canvas=(1856, 960), contain=tuple(contain))
    print(f"OK: {saved.name} ({len(doc['elements'])} эл.)")
