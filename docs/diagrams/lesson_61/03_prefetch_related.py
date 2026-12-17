"""Схема 03: prefetch_related('tags') — два запроса и склейка в Python.

Вопрос схемы: как загрузить много тегов (ManyToManyField) без N+1. Django
делает SELECT постов, затем один SELECT тегов WHERE post_id IN (20, 19, 16,
15, 14) и раскладывает теги по постам в Python. Внизу — правило выбора между
select_related и prefetch_related, ловушка select_related('tags') и итог
по /posts/: было 14 запросов → стало 5.

Код урока: blog/models.py (Post.tags), blog/views.py (post_list).
"""
import sys
from pathlib import Path

DIAGRAMS_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DIAGRAMS_ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import data  # noqa: E402
from skill_bridge import load_skill, new_document, save_scene  # noqa: E402

OUT = Path(__file__).resolve().parent / "03_prefetch_related.excalidraw"

CARD_W = 544
TOP_Y = 150
TOP_H = 350
BOTTOM_Y = 520
BOTTOM_H = 254
BAND_Y = 788
BAND_H = 100


def build() -> tuple[dict, list[tuple[str, str]]]:
    _, patterns, _, _ = load_skill()
    doc = new_document()
    contain: list[tuple[str, str]] = []

    patterns.text(
        doc,
        "title",
        "prefetch_related('tags'): много тегов — два запроса",
        64,
        44,
        38,
        family=9,
        color="ink",
    )
    patterns.text(
        doc,
        "subtitle",
        "Post.tags — ManyToManyField: SELECT постов, затем SELECT тегов WHERE post_id IN (...) и склейка в Python",
        64,
        98,
        21,
        family=9,
        color="muted",
    )

    # 1. Запрос во view
    patterns.card(
        doc,
        "query",
        64,
        TOP_Y,
        CARD_W,
        TOP_H,
        fill="pale",
        kicker="1. Запрос во view",
        note="blog/views.py · post_list",
    )
    contain.extend([("query-kicker", "query"), ("query-note", "query")])
    query_lines = [
        ("query-l1", "posts = (", 3, 17, "ink", 108),
        ("query-l2", "    Post.objects.filter(", 3, 17, "ink", 135),
        ("query-l3", '        status="published")', 3, 17, "ink", 162),
        ("query-l4", '    .prefetch_related("tags")', 3, 17, data.TAGS, 189),
        ("query-l5", '    .order_by("-id")', 3, 17, "ink", 216),
        ("query-l6", ")", 3, 17, "ink", 243),
        ("query-l7", "tags — ManyToManyField: тегов много", 9, 17, "muted", 282),
        ("query-l8", "prefetch_related — для связей «много»", 9, 17, "muted", 308),
    ]
    for tid, txt, fam, size, color, dy in query_lines:
        patterns.text(
            doc, tid, txt, 92, TOP_Y + dy, size, family=fam, color=color,
            group="query", max_width=CARD_W - 56,
        )
        contain.append((tid, "query"))

    # 2. SQL №1: посты
    patterns.card(
        doc,
        "posts-sql",
        656,
        TOP_Y,
        CARD_W,
        TOP_H,
        fill="sky",
        kicker="2. SQL №1: посты страницы",
        note="5 постов: 20, 19, 16, 15, 14",
    )
    contain.extend([("posts-sql-kicker", "posts-sql"), ("posts-sql-note", "posts-sql")])
    posts_sql = [
        ("posts-sql-l1", "SELECT blog_post.*", 3, 17, "ink", 108),
        ("posts-sql-l2", "FROM blog_post", 3, 17, "ink", 135),
        ("posts-sql-l3", "WHERE status = 'published'", 3, 17, "ink", 162),
        ("posts-sql-l4", "ORDER BY id DESC", 3, 17, "ink", 189),
        ("posts-sql-l5", "LIMIT 5", 3, 17, "ink", 216),
        ("posts-sql-l6", "Первым запросом Django берёт посты", 9, 17, "muted", 282),
        ("posts-sql-l7", "страницы — один SELECT.", 9, 17, "muted", 308),
    ]
    for tid, txt, fam, size, color, dy in posts_sql:
        patterns.text(
            doc, tid, txt, 684, TOP_Y + dy, size, family=fam, color=color,
            group="posts-sql", max_width=CARD_W - 56,
        )
        contain.append((tid, "posts-sql"))

    # 3. SQL №2: теги одним запросом
    patterns.card(
        doc,
        "tags-sql",
        1248,
        TOP_Y,
        CARD_W,
        TOP_H,
        fill="pale",
        kicker="3. SQL №2: теги одним запросом",
        note="WHERE post_id IN (20, 19, 16, 15, 14)",
    )
    contain.extend([("tags-sql-kicker", "tags-sql"), ("tags-sql-note", "tags-sql")])
    tags_sql = [
        ("tags-sql-l1", "SELECT blog_tag.*", 3, 16, "ink", 108),
        ("tags-sql-l2", "FROM blog_tag", 3, 16, "ink", 132),
        ("tags-sql-l3", "INNER JOIN blog_post_tags", 3, 16, data.TAGS, 156),
        ("tags-sql-l4", "  ON blog_tag.id =", 3, 16, "ink", 180),
        ("tags-sql-l5", "     blog_post_tags.tag_id", 3, 16, "ink", 204),
        ("tags-sql-l6", "WHERE blog_post_tags.post_id IN", 3, 16, "ink", 228),
        ("tags-sql-l7", "  (20, 19, 16, 15, 14)", 3, 16, "ink", 252),
        ("tags-sql-l8", "ORDER BY blog_tag.name", 3, 16, "ink", 276),
        ("tags-sql-l9", "1 доп. запрос на связь, но не N", 9, 16, "ink", 312),
    ]
    for tid, txt, fam, size, color, dy in tags_sql:
        patterns.text(
            doc, tid, txt, 1276, TOP_Y + dy, size, family=fam, color=color,
            group="tags-sql", max_width=CARD_W - 56,
        )
        contain.append((tid, "tags-sql"))

    mid_y = TOP_Y + TOP_H / 2
    patterns.arrow(doc, "arrow-1", "query", "posts-sql", [(620, mid_y), (644, mid_y)])
    patterns.arrow(doc, "arrow-2", "posts-sql", "tags-sql", [(1212, mid_y), (1236, mid_y)])

    # Правило выбора
    patterns.card(
        doc,
        "rule",
        64,
        BOTTOM_Y,
        848,
        BOTTOM_H,
        fill="sky",
        kicker="Правило выбора",
    )
    contain.append(("rule-kicker", "rule"))
    rule_lines = [
        ("rule-l1", "один объект (FK) → select_related", 3, 18, data.CATEGORY, 96),
        ("rule-l2", "много объектов (M2M) → prefetch_related", 3, 18, data.TAGS, 132),
        ("rule-l3", "ForeignKey: у поста одна категория — JOIN в том же SELECT.", 9, 18, "ink", 172),
        ("rule-l4", "ManyToMany: у поста много тегов — 2 запроса и склейка в Python.", 9, 18, "ink", 204),
    ]
    for tid, txt, fam, size, color, dy in rule_lines:
        patterns.text(
            doc, tid, txt, 92, BOTTOM_Y + dy, size, family=fam, color=color,
            group="rule", max_width=848 - 56,
        )
        contain.append((tid, "rule"))

    # Ловушки
    patterns.card(
        doc,
        "trap",
        944,
        BOTTOM_Y,
        848,
        BOTTOM_H,
        fill="pale",
        kicker="Ловушки",
    )
    contain.append(("trap-kicker", "trap"))
    trap_lines = [
        ("trap-l1", "Post.objects.select_related('tags') → FieldError", 3, 18, "warn", 90),
        ("trap-l2", "tags — M2M: select_related умеет только один объект (ForeignKey).", 9, 17, "ink", 124),
        ("trap-l3", "post.tags.all — берёт теги из кэша prefetch", 3, 17, "ink", 156),
        ("trap-l4", ".filter() и .order_by() сбрасывают кэш — снова SQL.", 9, 17, "muted", 188),
        ("trap-l5", "Оба метода ленивы: SQL уходит при вычислении QuerySet.", 9, 17, "muted", 218),
    ]
    for tid, txt, fam, size, color, dy in trap_lines:
        patterns.text(
            doc, tid, txt, 972, BOTTOM_Y + dy, size, family=fam, color=color,
            group="trap", max_width=848 - 56,
        )
        contain.append((tid, "trap"))

    # Итог
    patterns.card(
        doc,
        "band",
        64,
        BAND_Y,
        1728,
        BAND_H,
        fill="sky",
        kicker="Итог на /posts/: было 14 запросов → стало 5",
    )
    contain.append(("band-kicker", "band"))
    patterns.text(
        doc,
        "band-text",
        "2 COUNT(*) + annotate категорий + SELECT постов с INNER JOIN + "
        "SELECT тегов WHERE post_id IN (...) = 5.",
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
