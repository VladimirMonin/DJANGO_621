---
type: lesson
status: final
created: 2026-12-16
updated: 2026-12-17
tags: [django, python, 621, ddt, debug_toolbar, htmx]
summary: |
  Установка и подключение Django Debug Toolbar: пакет, INSTALLED_APPS,
  DebugToolbarMiddleware, INTERNAL_IPS, debug_toolbar_urls при DEBUG, проверка
  на 127.0.0.1 и разбор HTMX-запроса через вкладку История и кнопку Switch.
related: ["[[61_ddt_panels]]", "[[61_select_prefetch]]", "[[61_caching]]"]
---

# Django Debug Toolbar: подключаем панель отладки

**Django Debug Toolbar** (сокращённо DDT) — панель отладки, которая показывает, что Django успел сделать при сборке страницы: какие SQL-запросы ушли в базу, какие шаблоны отрисовались, сколько занял каждый шаг. Без неё оптимизацию начинают наугад, а с ней видно каждый лишний запрос и каждую строку кода, которая его вызвала.

Это последнее занятие курса: сначала подключаем инструмент, затем с его помощью находим проблему N+1, знакомимся с кэшированием и доводим до ума админку. Панель ставится один раз и дальше работает на каждой странице, пока включён `DEBUG`.

## 🛠️ Установка пакета

Пакет ставится в окружение проекта. В нашем проекте зависимости ведёт `uv`, поэтому команда одна; вариант с `pip` оставлен комментарием на случай другого окружения.

```bash
# команда в корне проекта
uv add django-debug-toolbar
# альтернатива, если зависимости ставятся через pip:
# pip install django-debug-toolbar
```

## 📚 Настройка config/settings.py

В настройках нужны три правки: приложение, middleware и список доверенных локальных адресов. Приложение добавляется в `INSTALLED_APPS` после служебного `staticfiles` — так велит документация пакета, чтобы шаблоны и статика панели находились раньше остальных приложений.

```python
# config/settings.py — фрагмент INSTALLED_APPS
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # DDT идет перед всеми остальными
    'debug_toolbar',
    # ПОСЛЕ СЛУЖЕБНЫХ НО до ваших приложений, подключаем Django HTMX
    'django_htmx',
    'django_extensions',
    # ВАЖНО! Авторские Django APP регистрируются ПОСЛЕ служебных
    'blog',
]
```

Middleware ставится как можно выше — сразу после `SecurityMiddleware`. Оно встраивает панель в готовый HTML-ответ и собирает статистику запроса; если поставить его ниже, часть middleware успеет отработать вне замера.

```python
# config/settings.py — фрагмент MIDDLEWARE
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    # DDT идет сразу после SecurityMiddleware
    "debug_toolbar.middleware.DebugToolbarMiddleware",
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    # После CommonMiddleware подключаем Django HTMX Middleware
    'django_htmx.middleware.HtmxMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]
```

В самом низу файла — список `INTERNAL_IPS`. Только для адресов из этого списка панель вообще показывается, поэтому в боевом проекте он пустой, а локально в нём один `127.0.0.1`.

```python
# config/settings.py
# Некий разрешенный список IP адресов для DDT, чтобы он работал только на локальном компьютере
INTERNAL_IPS = ["127.0.0.1"]
```

## 🔗 Маршруты в config/urls.py

Панель — это не только middleware, но и служебные страницы со своими статическими файлами. Их подключает функция `debug_toolbar_urls()`, и вызывать её нужно только при `DEBUG`, иначе маршруты отладки останутся в боевом проекте.

```python
# config/urls.py
from django.contrib import admin
from django.urls import path
from blog import views

from django.conf import settings
from django.conf.urls.static import static

from debug_toolbar.toolbar import debug_toolbar_urls

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.index, name="home"),
    # Основной маршрут с блогом и поисками
    path("posts/", views.post_list, name="post_list"),
    # Два маршрута - вероятно один останется?)
    path("posts/<int:post_id>/", views.post_detail, name="post_detail"),
    path(
        "posts/by-slug/<slug:post_slug>/", views.post_detail, name="post_detail_by_slug"
    ),
    # Маршрут для обновления ОДНОЙ карточки через AJAX HTMX
    path(
        "posts/card/<slug:post_slug>/",
        views.post_card_fragment,
        name="post_card_fragment",
    ),
    path("lab/filters/", views.lab_filters, name="lab_filters"),
]

# Если включен DEBUG, то подключаем статические файлы и медиа-файлы
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    # Подключаем маршруты для DDT
    urlpatterns += debug_toolbar_urls()
```

> [!warning] Без `debug_toolbar_urls()` панель не заработает
> Middleware вклеивает разметку панели, но её скрипты и стили отдаются по служебному адресу `/__debug__/`, который регистрирует именно `debug_toolbar_urls()`. Забыли строку в `urls.py` — панель либо не появится, либо останется без оформления.

## 🧪 Проверка на 127.0.0.1

Запускаем сервер обычной командой `uv run python manage.py runserver` и открываем `http://127.0.0.1:8000/posts/`. Справа появится вертикальная панель **DjDT** — её вкладки и счётчики разобраны в заметке [[61_ddt_panels]].

> [!note] Адрес именно `127.0.0.1`, а не `localhost`
> `INTERNAL_IPS` сравнивается с IP клиента, а `localhost` в Windows может превратиться в `::1` — тогда панель молча не появится. И ещё одно условие: `DEBUG` должен быть истинным, при `DEBUG = False` панели нет.

## ⚠️ DDT и HTMX: вкладка История и Switch

Панель обновляется только при полной загрузке страницы. `DebugToolbarMiddleware` вклеивает свою разметку перед закрывающим `</body>`, а HTMX-запрос получает лишь кусочек HTML без `</body>` — поэтому цифры в открытой панели после фонового запроса не меняются, хотя SQL на сервере честно выполнился. Для обычной проверки страницы целиком нажимаем **F5**.

Чтобы увидеть запросы конкретного HTMX-обмена, пользуются вкладкой **История**: там журнал последних запросов к серверу, включая редиректы и фоновые вызовы. Нажимаем **Refresh**, находим нужную строку и щёлкаем **Switch** — панель переключится на статистику этого запроса.

![Вкладка «История» панели DjDT: одна запись GET /posts/card/microverse-battery-went-on-vacation/ со статусом 200 и кнопкой Switch](../images/61_ddt_history_switch.webp)

В таблице «Истории» пять колонок: время запроса, метод, путь, «Запрос переменных» с кнопкой `+` (раскрывает GET/POST-параметры, cookies и сессию), статус ответа и кнопка **Switch**. У нас в журнале — HTMX-запрос карточки поста по slug, ответ `200`.

После нажатия **Switch** открываем вкладку **SQL** — в ней остаются только запросы выбранного HTMX-вызова. На скриншоте их четыре, и они укладываются в 0,49 мс.

![Вкладка SQL после Switch на HTMX-запросе карточки: SELECT поста по slug, COUNT опубликованных, категория по id=1 и теги по post_id=8](../images/61_ddt_sql_htmx_card.webp)

В списке видно всю цепочку фрагмента: выборка поста по slug с `LIMIT 21` (`get_object_or_404`), `SELECT COUNT(*)` из контекст-процессора для счётчика в шапке, отдельный запрос категории по `id = 1` и запрос тегов по `post_id = 8`. Категория и теги идут отдельными запросами, потому что в `post_card_fragment` жадной загрузки пока нет — это отличный пример того, что ещё можно оптимизировать (подробнее в [[61_select_prefetch]]).

## 🔗 Что дальше

Панель подключена — теперь разберём её вкладки и выберем четыре главные: [[61_ddt_panels]]. Как жадная загрузка убирает лишние SQL-запросы — [[61_select_prefetch]], как кэш убирает повторные — [[61_caching]].
