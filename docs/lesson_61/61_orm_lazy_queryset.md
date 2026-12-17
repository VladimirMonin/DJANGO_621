---
type: lesson
status: final
created: 2026-12-16
updated: 2026-12-17
tags: [django, python, 621, orm, queryset, lazy]
summary: |
  Ленивость QuerySet: какие методы только строят запрос, а какие запускают SQL,
  кэш результатов внутри QuerySet, где именно вычисляется цепочка в post_list и
  как проверить ленивость в shell_plus с флагом --print-sql.
related: ["[[61_select_prefetch]]", "[[61_django_debug_toolbar]]", "[[60_post_list_view]]"]
---

# Ленивость QuerySet: когда Django идёт в базу

Прежде чем считать запросы в Debug Toolbar, нужно понять главное свойство ORM: `QuerySet` в Django **ленивый**. Пока вы нанизываете фильтры и сортировки, база данных не получает ни одного запроса — Django лишь запоминает, какой SQL нужно будет собрать. Запрос уходит только в тот момент, когда результат действительно понадобился.

## 📚 Что уходит в базу, а что нет

Методы `QuerySet` делятся на две группы: одни лишь дописывают кусочек SQL к будущему запросу, другие требуют данных прямо сейчас и потому запускают выполнение.

| Действие | Уходит ли SQL |
|---|---|
| `.filter()`, `.exclude()`, `.order_by()`, `.annotate()` | нет — только строится запрос |
| `.select_related()`, `.prefetch_related()` | нет — лишь план жадной загрузки |
| срез `[:5]` | нет — к запросу добавится `LIMIT` |
| цикл `for`, `list()`, `len()`, `bool()` | да |
| индекс `qs[0]` | да |
| `.count()`, `.exists()`, `.first()` | да, каждый своим запросом |
| вывод объекта в консоли (`repr()`) | да |

Вот та же цепочка, что стоит в `post_list`: внешне это одна переменная `posts`, а на деле — только описание будущего запроса.

```python
# blog/views.py — фрагмент post_list: QuerySet постов
posts = (
    Post.objects.filter(status="published")  # только опубликованные
    .select_related("category")  # жадно тянем категории
    .prefetch_related("tags")  # жадно тянем теги
    .order_by("-id")  # свежие сверху
)
```

> [!note] QuerySet запоминает результат
> Первый проход по `posts` выполняет запрос и складывает объекты во внутренний кэш QuerySet. Второй цикл `for post in posts` по **тому же** объекту в базу не идёт. Но новый вызов `Post.objects.filter(...)` создаёт новый QuerySet — и новый запрос.

## 🧪 Где QuerySet вычисляется в post_list

После создания `posts` вью добавляет к нему фильтры по категории и поиску — они так же ленивы. Первое реальное обращение к базе происходит на пагинации: `Paginator` должен знать общее число записей, поэтому делает `SELECT COUNT(*)`, а `get_page()` забирает срез страницы с `ORDER BY ... LIMIT 5`.

```python
# blog/views.py — фрагмент post_list: пагинация
page_number = request.GET.get("page", 1)
paginator = Paginator(posts, 5)
page_obj = paginator.get_page(page_number)
```

Отдельная строка со счётчиками категорий — тоже ленивый QuerySet. SQL с `annotate` уйдёт только тогда, когда шаблон начнёт цикл `{% for category in categories %}`. Если шаблон взял этот блок из кэша и в цикл не зашёл, запрос не выполнится вовсе — этот эффект мы увидим в заметке [[61_caching]].

```python
# blog/views.py — фрагмент post_list: счётчики категорий
categories = Category.objects.annotate(
    posts_count=Count("posts", filter=Q(posts__status="published"))
)
```

Проверить ленивость удобно в `shell_plus` с флагом `--print-sql`: он печатает каждый SQL-запрос в момент выполнения.

```bash
# команда в корне проекта
uv run python manage.py shell_plus --print-sql
```

```python
# пример для shell_plus — фрагмент цепочки из blog/views.py
posts = Post.objects.filter(status="published").order_by("-id")
# пока SQL не напечатан: запрос только собран

list(posts)  # здесь уходит SELECT ... WHERE status = 'published' ORDER BY id DESC

for post in posts:  # повторный проход по тому же QuerySet — без SQL
    print(post.title)
```

## ⚠️ Ловушки ленивости

> [!warning] `if posts:` — это уже запрос
> Проверка `if posts:` или `bool(posts)` заставляет Django вытащить все записи, чтобы понять, пуст ли QuerySet. Если нужно только «есть ли хоть что-то», дешевле `.exists()`, а если нужно число — `.count()`.

**Лень заканчивается на связанных объектах.** Когда шаблон в цикле доходит до `post.category.name` или `post.tags.all`, Django идёт в базу за каждой карточкой отдельно — это и есть проблема N+1, разобранная в [[61_select_prefetch]].

## 🔗 Что дальше

Как забрать связанные категории и теги заранее, одним-двумя запросами вместо десяти, — в заметке [[61_select_prefetch]]. Как подключить панель, которая показывает эти запросы, — в [[61_django_debug_toolbar]].
