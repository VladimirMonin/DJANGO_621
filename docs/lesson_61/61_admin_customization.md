---
type: lesson
status: final
created: 2026-12-16
updated: 2026-12-17
tags: [django, python, 621, admin, customization]
summary: |
  Русификация и брендирование админки: LANGUAGE_CODE, verbose_name приложения,
  заголовки admin.site, Meta и verbose_name полей в моделях, полный
  BlogAdmin/CategoryAdmin/TagAdmin — prepopulated_fields, list_editable,
  filter_horizontal, fieldsets, превью обложки через format_html и mass-actions
  со сбросом кэша published_count.
related: ["[[61_caching]]", "[[61_select_prefetch]]"]
---

# Кастомизация админки: русский язык, бренд и удобные списки

Админка Django из коробки умеет всё нужное редактору, но выглядит стандартно: английское **BLOG** в меню, «Администрирование Django» в шапке, колонки с именами атрибутов и безликие `Category object (1)` в выпадашках. Сегодня доводим её до рабочего вида — это последняя тема курса, и вся настройка живёт в четырёх файлах: `config/settings.py`, `blog/apps.py`, `blog/models.py` и `blog/admin.py`.

## 📚 Язык интерфейса

Стандартная админка Django переведена на десятки языков, и переключается она одной настройкой в `config/settings.py`. У нас уже стоит `ru-RU` — это надо просто сверить с группой.

```python
# config/settings.py — фрагмент настроек языка
# Русский язык - это ru-RU

LANGUAGE_CODE = 'ru-RU'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_TZ = True
```

## 🔗 Название приложения

По умолчанию в меню админки приложение подписано латиницей — **BLOG**. Русское имя задаётся в конфиге приложения `blog/apps.py` полем `verbose_name`.

```python
# blog/apps.py
from django.apps import AppConfig


class BlogConfig(AppConfig):
    name = 'blog'
    verbose_name = 'Блог'
```

В Django 6.x `BlogConfig` подхватывается автоматически, даже когда в `INSTALLED_APPS` записано просто `'blog'`. Если у кого-то заголовок всё равно остался `BLOG`, нужно заменить в `config/settings.py` запись `'blog'` на `'blog.apps.BlogConfig'` и перезапустить сервер.

## 🛠️ Заголовки админки

Заголовки самой админки задаются в `blog/admin.py` до регистрации моделей: синяя шапка сверху, подпись вкладки браузера и подзаголовок на главной странице `/admin/`.

```python
# blog/admin.py
admin.site.site_header = "Межпространственный блог — Админка"  # синяя шапка сверху
admin.site.site_title = "Админка блога"  # заголовок вкладки браузера (<title>)
admin.site.index_title = "Управление контентом"  # подзаголовок на главной /admin/
```

Открываем `/admin/` — вместо «Администрирование Django» наша шапка, вместо `BLOG` — «Блог».

## 📚 Русские названия в моделях

Названия таблиц, колонок и выпадающих списков в админке берутся не из `admin.py`, а из метаданных моделей в `blog/models.py` — и там они уже прописаны. Работают три уровня.

**Уровень модели — `class Meta`.** `verbose_name` идёт в единственное число (кнопка «Добавить…», заголовок формы), `verbose_name_plural` — в множественное (пункт меню, заголовок списка).

```python
# blog/models.py — фрагмент Meta у Post
class Meta:
    verbose_name = "Публикация"
    verbose_name_plural = "Публикации"
    ordering = ["id"]
```

То же самое у `Category` (`"Категория"` / `"Категории"`) и `Tag` (`"Тег"` / `"Теги"`).

**Уровень поля — `verbose_name`.** По умолчанию админка показывает имя атрибута (`title`, `created_at`), а с `verbose_name` — русскую подпись. В проекте используется именованный аргумент: так читаемо и явно.

```python
# blog/models.py — фрагмент полей Post
title = models.CharField(verbose_name="Заголовок", max_length=200)
text = models.TextField(verbose_name="Текст")
category = models.ForeignKey(
    Category,
    verbose_name="Категория",
    on_delete=models.PROTECT,
    related_name="posts",
)
slug = models.SlugField(verbose_name="Слаг", unique=True)
tags = models.ManyToManyField(
    Tag, verbose_name="Teги", related_name="posts", blank=True
)
status = models.CharField(
    verbose_name="Статус",
    max_length=10,
    choices=Status.choices,
    default=Status.DRAFT,
)
views = models.PositiveBigIntegerField(verbose_name="Просмотры", default=0)
```

**Уровень значений — `TextChoices` и `__str__`.** В `Post.Status` пара `("draft", "Черновик")` означает: в базе хранится короткий код `"draft"`, а в админке, фильтрах и `get_status_display()` пользователь видит «Черновик». Метод `__str__` превращает безликие `Category object (1)` в понятные названия в выпадашках и связанных полях.

```python
# blog/models.py — фрагмент Post: Status и __str__
class Status(models.TextChoices):
    DRAFT = "draft", "Черновик"
    PUBLISHED = "published", "Опубликован"

def __str__(self):
    return self.title
```

> [!note] Миграции: что нужно, а что нет
> Русские `verbose_name` в `blog/apps.py` и заголовки в `blog/admin.py` — это не структура базы, миграции для них не нужны. Изменения `Meta` и `verbose_name` полей в моделях Django фиксирует в миграции (`AlterModelOptions` / `AlterField`), хотя таблицу в SQLite это не меняет. У нас все русские подписи уже прописаны в `blog/models.py`, поэтому сегодня миграций делать не придётся.

## 🛠️ Полный admin.py: список постов

Категории и теги получают минимум: колонки, поиск и автозаполнение слага из названия (встроенный `urlify.js` сам транслитерирует кириллицу: «Наука» → «nauka»).

```python
# blog/admin.py — админки Category и Tag
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "slug")
    search_fields = ("name", "slug")
    # Автозаполнение слага из названия прямо в браузере (встроенный urlify.js
    # сам транслитерирует кириллицу в латиницу: «Наука» -> «nauka»)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "slug")
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
```

У публикаций настраиваем список: колонки, ссылки для перехода в форму, редактирование статуса прямо в таблице, поиск, фильтры справа и удобный двухколоночный выбор тегов.

```python
# blog/admin.py — PostAdmin: список, поиск, фильтры, действия
@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    # Колонки в таблице списка постов (image_thumb — наш метод ниже)
    list_display = (
        "id",
        "image_thumb",
        "title",
        "category",
        "status",
        "views",
        "rating",
    )

    # Какие колонки будут кликабельными ссылками для перехода в редактирование
    list_display_links = ("id", "title")

    # Поля, которые можно менять прямо в общем списке, не заходя внутрь поста
    # (нельзя ставить сюда поля из list_display_links — будет ошибка admin.E124)
    list_editable = ("status",)

    # Поиск по полям, фильтры справа и удобный виджет выбора тегов
    search_fields = ("title", "text", "slug", "author")
    list_filter = ("status", "category", "rating")
    filter_horizontal = ("tags",)

    # Автогенерация слага из заголовка при создании нового поста
    prepopulated_fields = {"slug": ("title",)}

    # Поля «только для чтения» (даты auto_now/auto_now_add нельзя редактировать,
    # а image_preview — наш кастомный метод для показа большой обложки в форме)
    readonly_fields = ("views", "created_at", "updated_at", "image_preview")

    # Количество записей на странице и навигация по датам сверху (опционально)
    list_per_page = 10
    date_hierarchy = "created_at"

    # Регистрируем свои массовые действия (выпадашка «Действие» над таблицей)
    actions = ["make_published", "make_draft"]
```

## 🛠️ fieldsets и превью обложки

Форма редактирования поста длинная, поэтому поля сгруппированы в три секции. У последней стоит класс `collapse` — по умолчанию она свёрнута и открывается по клику «Показать».

```python
# blog/admin.py — PostAdmin: группировка полей формы
    # Группировка полей внутри формы редактирования поста по логическим секциям
    fieldsets = (
        (
            "Основное",
            {
                "fields": (
                    "title",
                    "slug",
                    "author",
                    "category",
                    "description",
                    "text",
                ),
            },
        ),
        (
            "Обложка и теги",
            {
                "fields": ("image", "image_preview", "tags"),
            },
        ),
        (
            "Публикация и статистика",
            {
                "fields": ("status", "rating", "views", "created_at", "updated_at"),
                # "collapse" сворачивает секцию по умолчанию — открывается по клику «Показать»
                "classes": ("collapse",),
            },
        ),
    )
```

Колонка `image_thumb` в списке и поле `image_preview` в форме — наши методы. Они собирают тег `<img>` через `format_html`: обычную строку с HTML Django заэкранирует, и вместо картинки пользователь увидит текст тега. Декоратор `@admin.display(description=...)` задаёт подпись колонки.

```python
# blog/admin.py — PostAdmin: кастомные колонки и превью
    # --- Кастомные колонки и превью ---
    # format_html безопасно вставляет HTML-тег <img> (обычную строку Django заэкранирует)
    @admin.display(description="Обложка")
    def image_thumb(self, obj):
        # Обязательно проверяем if obj.image: у поста id=9 нет обложки, без проверки список упадёт!
        if obj.image:
            return format_html(
                '<img src="{}" style="height:36px;border-radius:4px;">',
                obj.image.url,
            )
        return "—"

    @admin.display(description="Превью обложки")
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-height:180px;border-radius:8px;">',
                obj.image.url,
            )
        return "Обложка не загружена"
```

## 🛠️ Массовые действия и сброс кэша

В выпадашке «Действие» над списком постов появляются два наших пункта: опубликовать отмеченные галочками посты или перевести их в черновики. `queryset` — это QuerySet отмеченных записей; `update()` меняет статус одним SQL-запросом. После этого действия сбрасывают кэш `published_count`, иначе счётчик в шапке отставал бы до 60 секунд — та самая связка с первой половиной занятия.

```python
# blog/admin.py — PostAdmin: массовые действия
    # --- Свои массовые действия (Actions) ---
    @admin.action(description="Опубликовать выбранные посты")
    def make_published(self, request, queryset):
        # queryset — это QuerySet всех постов, отмеченных галочками в таблице
        updated = queryset.update(status=Post.Status.PUBLISHED)
        # Сбрасываем кэш счётчика в шапке, чтобы число обновилось сразу, не дожидаясь 60 сек
        cache.delete("published_count")
        self.message_user(request, f"Опубликовано постов: {updated}")

    @admin.action(description="Перевести выбранные посты в черновики")
    def make_draft(self, request, queryset):
        updated = queryset.update(status=Post.Status.DRAFT)
        cache.delete("published_count")
        self.message_user(request, f"Переведено в черновики: {updated}")
```

Для работы действий в шапке `blog/admin.py` должны быть импорты `from django.core.cache import cache` и `from django.utils.html import format_html` — они там есть; зачем нужен `cache`, подробно разобрано в [[61_caching]].

## ⚠️ Ловушки админки

**`admin.E124`.** Одно и то же поле нельзя одновременно положить в `list_display_links` и `list_editable`: ссылка на пост не может быть сразу и полем-выпадашкой. Django остановит проверку с ошибкой `admin.E124` ещё до запуска.

> [!warning] `if obj.image` обязателен
> В `image_thumb` и `image_preview` проверка `if obj.image:` спасает от падения: у поста `id=9` нет обложки, и обращение к `obj.image.url` без проверки уронит всю страницу списка в `/admin/` с `ValueError`. Шаблонная ветка `{% if %}` для этого не годится — это Python-метод админки.

## 🔗 Что дальше

Курс на этом заканчивается: у нас рабочая админка, инструмент отладки, жадная загрузка и кэш. Повторить, как считалось число запросов и что ушло в кэш, можно по заметкам [[61_select_prefetch]] и [[61_caching]].
