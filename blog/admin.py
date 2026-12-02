from django.contrib import admin
from .models import Category, Post, Tag

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "slug") # какие поля показывать в списке категорий
    search_fields = ("name", "slug") # какие поля будут участвовать в поиске по категориям


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "slug", "category") # какие поля показывать в списке публикаций
    search_fields = ("title", "text", "slug") # какие поля будут участвовать в поиске по публикациям
    list_filter = ("category",) # по каким полям можно фильтровать публикации
    filter_horizontal = ("tags",) # для ManyToMany поля, чтобы выбирать теги в виде горизонтального списка

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "slug") # какие поля показывать в списке тегов
    search_fields = ("name", "slug") # какие поля будут участвовать в поиске по тегам