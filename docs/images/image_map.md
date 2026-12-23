---
type: moc
status: active
created: 2026-12-14
updated: 2026-12-21
tags: [изображения, 621, 61, 62]
summary: |
  Карта изображений проекта: какая картинка в какой заметке и разделе используется;
  уроки 60 и 61 — скриншоты DDT и диаграммы N+1/select_related/prefetch_related,
  урок 62 — скриншоты DevTools, формы и CSRF плюс четыре инфографики.
---

# 🖼️ Карта изображений

Все картинки лежат здесь, в `docs/images/`. Каждая строка — место вставки картинки в конкретную заметку: если строка есть, значит картинка вставлена и подписана. При удалении картинки строка удаляется.

## 🗺️ Где что используется

| Файл | Урок | Заметка | Раздел | Что показывает |
|---|---|---|---|---|
| `60_diagram_template_view.svg` | 60 | [60_post_list_view](../lesson_60/60_post_list_view.md) | Вступление | схема обмена: форма → GET-параметры → вью post_list → контекст → шаблон → вся страница или фрагмент #results |
| `61_ddt_panel.webp` | 61 | [61_ddt_panels](../lesson_61/61_ddt_panels.md) | Вступление | боковая панель DjDT: вкладки со сводками — История /posts/, Версии Django 6.1.2, Время 202.29ms, Настройки, Заголовки, Запрос post_list, SQL 14 запросов за 2.54 мс, Статические файлы, Шаблоны, Оповещения, Кэш, Сигналы, Tasks, Community |
| `61_ddt_history_switch.webp` | 61 | [61_django_debug_toolbar](../lesson_61/61_django_debug_toolbar.md) | DDT и HTMX: вкладка История и Switch | вкладка «История»: запись GET /posts/card/microverse-battery-went-on-vacation/ со статусом 200 и кнопкой Switch |
| `61_ddt_sql_htmx_card.webp` | 61 | [61_django_debug_toolbar](../lesson_61/61_django_debug_toolbar.md) | DDT и HTMX: вкладка История и Switch | вкладка SQL после Switch на HTMX-запросе карточки: 4 запроса — пост по slug, COUNT опубликованных, категория по id=1, теги по post_id=8 |
| `61_ddt_sql_n_plus_one.webp` | 61 | [61_select_prefetch](../lesson_61/61_select_prefetch.md) | Проблема N+1 в цифрах DDT | вкладка SQL до оптимизации: 14 запросов на /posts/ (12 похожих, 4 дубликата), два COUNT, annotate категорий, посты LIMIT 5 и N+1 по категориям (дубли id=2, id=4) и тегам (post_id 20, 19, 16, 15, 14) |
| `61_diagram_n_plus_one.svg` | 61 | [61_select_prefetch](../lesson_61/61_select_prefetch.md) | Как выглядит N+1 на схеме | диаграмма: шаблон перебирает 5 постов, обращения к category и tags запускают отдельный SELECT на каждую карточку |
| `61_diagram_select_related.svg` | 61 | [61_select_prefetch](../lesson_61/61_select_prefetch.md) | select_related: один JOIN | диаграмма: один SELECT с INNER JOIN соединяет пост и его категорию, категория приходит в том же запросе |
| `61_diagram_prefetch_related.svg` | 61 | [61_select_prefetch](../lesson_61/61_select_prefetch.md) | prefetch_related: два запроса и склейка в Python | диаграмма: SELECT постов + SELECT тегов WHERE post_id IN (...), склейка результатов в Python |
| `61_ddt_sql_eager_loading.webp` | 61 | [61_select_prefetch](../lesson_61/61_select_prefetch.md) | Применение в post_list | вкладка SQL после жадной загрузки: 5 запросов вместо 14 — два COUNT, annotate категорий, посты с INNER JOIN и LIMIT 5, теги через IN (20, 19, 16, 15, 14) |
| `61_ddt_sql_cache_before.webp` | 61 | [61_caching](../lesson_61/61_caching.md) | Первый запрос: 5 запросов с двумя COUNT | вкладка SQL до записи в кэш: 5 запросов — два SELECT COUNT(*), annotate категорий, посты с JOIN и LIMIT 5, теги через IN |
| `61_ddt_sql_cache_after.webp` | 61 | [61_caching](../lesson_61/61_caching.md) | Повторный запрос: 4 запроса | вкладка SQL после записи в кэш: 4 запроса, остался один SELECT COUNT(*), запросы категорий, постов и тегов на месте |
| `61_ddt_cache_tab_single.webp` | 61 | [61_caching](../lesson_61/61_caching.md) | Вкладка Кэш: один вызов get_or_set | вкладка «Кэш»: один вызов get_or_set с ключом published_count и timeout=60, бэкенд default (LocMemCache), 1 хит, 0 промахов, 0,02 мс, предупреждение DDT о статистике |
| `61_ddt_sql_template_cache.webp` | 61 | [61_caching](../lesson_61/61_caching.md) | Третий запрос: 3 запроса без annotate | вкладка SQL после кэша и шаблонного кэша: 3 запроса — COUNT, посты с JOIN и LIMIT 5, теги через IN; запроса annotate категорий нет |
| `61_ddt_cache_tab_template.webp` | 61 | [61_caching](../lesson_61/61_caching.md) | Вкладка Кэш после шаблонного кэша | вкладка «Кэш»: два вызова — get_or_set для published_count и get по ключу template.cache.categories_filter.3b59035bd3b34e30981dc990dd93acbb, 2 хита, 0,04 мс |
| `62_diagram_get_vs_post.webp` | 62 | [62_get_vs_post](../lesson_62/62_get_vs_post.md) | Схема: что где лежит | инфографика: GET — только заголовки и URL (пример /posts/?q=kitty&in=title), POST — заголовки и тело (поля формы, длинный текст, файлы); внизу — заголовки это конверт, тело — письмо, DevTools → Сеть → Заголовки / Запрос |
| `62_devtools_get_search_params.webp` | 62 | [62_get_vs_post](../lesson_62/62_get_vs_post.md) | GET в действии: поиск по блогу | вкладка «Заголовки» у GET /posts/?q=kitty: параметры запроса q=kitty, пустой cat и in=title, description, text |
| `62_devtools_post_admin_login.webp` | 62 | [62_get_vs_post](../lesson_62/62_get_vs_post.md) | POST в действии: вход в админку | вкладка «Сеть»: POST /admin/login/?next=/admin/ и вкладка «Запрос» с данными форм — csrfmiddlewaretoken, username, password, next |
| `62_admin_login_payload.webp` | 62 | [62_get_vs_post](../lesson_62/62_get_vs_post.md) | POST в действии: вход в админку | фрагмент «Данные форм» входа в админку: csrfmiddlewaretoken, username, password, next |
| `62_diagram_csrf_protection.webp` | 62 | [62_csrf_protection](../lesson_62/62_csrf_protection.md) | Атака и защита на одной схеме | инфографика: слева атака без токена — чужой POST, cookie, 403 Forbidden и CsrfViewMiddleware до вызова view; справа защита — cookie csrftoken, скрытое поле csrfmiddlewaretoken, сверка при POST, запрос проходит в post_detail |
| `62_csrf_403_post.webp` | 62 | [62_csrf_protection](../lesson_62/62_csrf_protection.md) | 403 в нашем блоге: форма без токена | страница «Ошибка доступа (403). Ошибка проверки CSRF. Запрос отклонён.» и POST /posts/by-slug/television-watched-us-back/ со статусом 403, в данных формы author_name и text, токена нет |
| `62_admin_login_csrf_input.webp` | 62 | [62_csrf_protection](../lesson_62/62_csrf_protection.md) | Тег {% csrf_token %} и скрытое поле | форма входа в админку и инспектор: внутри form method=post — скрытый input name=csrfmiddlewaretoken |
| `62_comment_form_csrf_input.webp` | 62 | [62_csrf_protection](../lesson_62/62_csrf_protection.md) | Тег {% csrf_token %} и скрытое поле | форма комментария под постом и инспектор: внутри form method=post class=comment-form — скрытый input name=csrfmiddlewaretoken |
| `62_comment_payload.webp` | 62 | [62_csrf_protection](../lesson_62/62_csrf_protection.md) | Что уходит в теле: токен и поля | данные формы комментария: csrfmiddlewaretoken, author_name «V», text «А где купить такие чипсики???!» |
| `62_diagram_post_detail_lifecycle.webp` | 62 | [62_comment_practice](../lesson_62/62_comment_practice.md) | Три ветки post_detail на схеме | инфографика: обычный GET — просмотр +1 и render; POST с ошибкой — просмотры не накручиваются, возврат author_name и text, render с ошибками; валидный POST — create, messages.success, redirect по post_detail_by_slug |
| `62_diagram_prg_and_f5.webp` | 62 | [62_prg_and_f5](../lesson_62/62_prg_and_f5.md) | Почему без редиректа дубль, а с ним нет | инфографика: без PRG POST → render() → 200 → F5 повторяет POST → дубль Comment #2; с PRG POST → messages.success → redirect → 302 → GET → 200 → F5 безопасен, messages живут один редирект |
