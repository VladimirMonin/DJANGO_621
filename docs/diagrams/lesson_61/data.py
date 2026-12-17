"""Данные урока 61: N+1 на списке постов, select_related и prefetch_related.

Числа и SQL — из реального прогона shell_plus --print-sql на /posts/
(blog/views.py, post_list; 5 карточек на странице).
"""

# Цвет понятия один во всех схемах урока:
CATEGORY = "blue"  # категория поста: ForeignKey, один объект
TAGS = "green"  # теги поста: ManyToManyField, много объектов

POST_IDS = (20, 19, 16, 15, 14)
BEFORE_TOTAL = 14
AFTER_TOTAL = 5

# 14 SQL-запросов на /posts/ до оптимизации: (этап, запрос)
BEFORE_QUERIES = [
    ("до цикла · пагинатор", "COUNT(*)"),
    ("до цикла · blog_info", "COUNT(*)  -- published_count"),
    ("до цикла · annotate категорий", "SELECT ... LEFT OUTER JOIN ... GROUP BY"),
    ("до цикла · посты страницы", "SELECT ... FROM blog_post ... LIMIT 5"),
    ("карточка 1 · категория", "SELECT ... FROM blog_category WHERE id = ?"),
    ("карточка 1 · теги", "SELECT ... FROM blog_tag JOIN blog_post_tags WHERE post_id = 20"),
    ("карточка 2 · категория", "SELECT ... FROM blog_category WHERE id = ?"),
    ("карточка 2 · теги", "SELECT ... FROM blog_tag JOIN blog_post_tags WHERE post_id = 19"),
    ("карточка 3 · категория", "SELECT ... FROM blog_category WHERE id = ?"),
    ("карточка 3 · теги", "SELECT ... FROM blog_tag JOIN blog_post_tags WHERE post_id = 16"),
    ("карточка 4 · категория", "SELECT ... FROM blog_category WHERE id = ?"),
    ("карточка 4 · теги", "SELECT ... FROM blog_tag JOIN blog_post_tags WHERE post_id = 15"),
    ("карточка 5 · категория", "SELECT ... FROM blog_category WHERE id = ?"),
    ("карточка 5 · теги", "SELECT ... FROM blog_tag JOIN blog_post_tags WHERE post_id = 14"),
]
