"""Схема 01: проблема N+1 на списке постов.

Вопрос схемы: почему шаблон со списком из 5 карточек превращается в лесенку
из 14 SQL-запросов. Основная мысль: 1 запрос за списком + N запросов на связи
(на каждой карточке шаблон обращается к post.category.name и post.tags.all).

Код урока: blog/views.py (post_list), blog/templates/blog/post_list.html,
context_processors.py (blog_info).
"""
import sys
from pathlib import Path

DIAGRAMS_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DIAGRAMS_ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import data  # noqa: E402
from skill_bridge import load_skill, new_document, save_scene  # noqa: E402

OUT = Path(__file__).resolve().parent / "01_n_plus_one.excalidraw"

CARD_W = 640
CARD_X = 64
CARD1_Y, CARD1_H = 160, 214
CARD2_Y, CARD2_H = 388, 262
CARD3_Y, CARD3_H = 664, 228

TABLE_X = 744
TABLE_Y = 208
TABLE_W = 1048


def build() -> tuple[dict, list[tuple[str, str]]]:
    _, patterns, _, _ = load_skill()
    doc = new_document()
    contain: list[tuple[str, str]] = []

    patterns.text(doc, "title", "Проблема N+1 на списке постов", 64, 44, 38, family=9, color="ink")
    patterns.text(
        doc,
        "subtitle",
        "Шаблон идёт по 5 карточкам и на каждой достаёт связи — база получает 14 запросов",
        64,
        98,
        21,
        family=9,
        color="muted",
    )

    # 1. Запрос за списком
    patterns.card(
        doc,
        "list",
        CARD_X,
        CARD1_Y,
        CARD_W,
        CARD1_H,
        fill="pale",
        kicker="1. Запрос за списком",
        note="blog/views.py · post_list",
    )
    contain.extend([("list-kicker", "list"), ("list-note", "list")])
    list_lines = [
        ("list-l1", 'Post.objects.filter(status="published")', 3, 18, "ink", 104),
        ("list-l2", '    .order_by("-id")', 3, 18, "ink", 136),
        ("list-l3", "Paginator(posts, 5) → 5 карточек на странице", 3, 17, "green", 174),
    ]
    for tid, txt, fam, size, color, dy in list_lines:
        patterns.text(
            doc, tid, txt, CARD_X + 28, CARD1_Y + dy, size, family=fam, color=color,
            group="list", max_width=CARD_W - 56,
        )
        contain.append((tid, "list"))

    # 2. Шаблон в цикле
    patterns.card(
        doc,
        "template",
        CARD_X,
        CARD2_Y,
        CARD_W,
        CARD2_H,
        fill="sky",
        kicker="2. Шаблон идёт по карточкам",
        note="blog/post_list.html",
    )
    contain.extend([("template-kicker", "template"), ("template-note", "template")])
    template_lines = [
        ("template-l1", "{% for post in posts %}", 3, 18, "ink", 108),
        ("template-l2", "{{ post.category.name }}", 3, 19, data.CATEGORY, 146),
        ("template-l3", "{{ post.tags.all }}", 3, 19, data.TAGS, 186),
        ("template-l4", "на каждой карточке — очередной запрос к базе", 9, 17, "muted", 226),
    ]
    for tid, txt, fam, size, color, dy in template_lines:
        patterns.text(
            doc, tid, txt, CARD_X + 28, CARD2_Y + dy, size, family=fam, color=color,
            group="template", max_width=CARD_W - 56,
        )
        contain.append((tid, "template"))

    # 3. Главная мысль
    patterns.card(
        doc,
        "rule",
        CARD_X,
        CARD3_Y,
        CARD_W,
        CARD3_H,
        fill="pale",
        kicker="3. Главная мысль",
    )
    contain.append(("rule-kicker", "rule"))
    rule_lines = [
        ("rule-l1", "1 запрос за списком", 9, 26, "ink", 98),
        ("rule-l2", "+ N запросов на связи", 9, 26, "warn", 134),
        ("rule-l3", "1 + N  ·  N = 5 × 2 = 10", 3, 20, "warn", 180),
    ]
    for tid, txt, fam, size, color, dy in rule_lines:
        patterns.text(
            doc, tid, txt, CARD_X + 28, CARD3_Y + dy, size, family=fam, color=color,
            group="rule", max_width=CARD_W - 56,
        )
        contain.append((tid, "rule"))

    # Лесенка SQL справа
    patterns.text(
        doc,
        "ladder-heading",
        "Лесенка SQL на /posts/ до оптимизации: 14 запросов",
        TABLE_X,
        156,
        23,
        family=9,
        color="green",
    )

    rows = [
        {"n": f"{index:02d}", "stage": stage, "sql": sql}
        for index, (stage, sql) in enumerate(data.BEFORE_QUERIES, start=1)
    ]
    patterns.table(
        doc,
        {
            "id_prefix": "sql",
            "x": TABLE_X,
            "y": TABLE_Y,
            "columns": [
                {"key": "n", "title": "№", "width": 56, "family": 3, "size": 15, "color": "muted"},
                {"key": "stage", "title": "Этап", "width": 300, "family": 9, "size": 15, "color": "muted"},
                {"key": "sql", "title": "SQL-запрос", "width": 692, "family": 3, "size": 15, "color": "ink"},
            ],
            "rows": rows,
            "row_height": 43,
            "header_height": 40,
            "padding": 18,
            "header_size": 16,
            "cell_size": 15,
            "line_step": 20,
        },
    )

    patterns.text(
        doc,
        "dup-note",
        "Дубли: SELECT категории по id=2 и id=4 уходил в базу дважды.",
        TABLE_X,
        864,
        17,
        family=9,
        color="warn",
        max_width=TABLE_W,
    )

    return doc, contain


if __name__ == "__main__":
    doc, contain = build()
    saved = save_scene(doc, OUT, canvas=(1856, 960), contain=tuple(contain))
    print(f"OK: {saved.name} ({len(doc['elements'])} эл.)")
