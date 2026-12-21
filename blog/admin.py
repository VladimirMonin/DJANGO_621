from django.contrib import admin
from django.core.cache import cache
from django.utils.html import format_html

from .models import Category, Post, Tag, Comment

# --- Брендирование стандартной админки ---
admin.site.site_header = "Межпространственный блог — Админка"  # синяя шапка сверху
admin.site.site_title = "Админка блога"  # заголовок вкладки браузера (<title>)
admin.site.index_title = "Управление контентом"  # подзаголовок на главной /admin/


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




@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("id", "author_name", "text", "post", "created_at")
    search_fields = ("author_name", "text")
