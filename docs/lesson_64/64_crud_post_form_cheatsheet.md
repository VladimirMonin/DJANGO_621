---
type: lesson
status: final
created: 2026-12-28
updated: 2026-12-29
tags: [django, python, 621, forms, views, crud, templates]
summary: |
  Итоговая шпаргалка отличий между post_create и post_edit, правила размещения
  ссылок навигации (ловушка NoReverseMatch) и чек-лист самопроверки.
related: ["[[64_post_create_and_files]]", "[[64_post_edit_instance]]", "[[64_universal_form_include]]", "[[64_image_validation_pillow]]"]
---

# Итоговая шпаргалка: `post_create` против `post_edit` и навигация

## 🎯 Сводная схема отличий

Обе вьюшки используют один и тот же класс `PostForm` и один и тот же шаблон `blog/templates/blog/post_form.html` (внутри которого подключён `form_include.html` с `is_multipart=True`). Отличаются только URL, наличие `instance=post` и подписи `page_title` / `submit_label` в контексте.

![Шпаргалка отличий post_create и post_edit: URL, аргументы PostForm, INSERT против UPDATE и общие части](../images/64_diagram_post_form_cheatsheet.webp)

Такую схему удобно держать под рукой при написании CRUD-форм для любой новой модели: форма, валидация и шаблон работают сразу на обе задачи.

## 📊 Сравнение в таблице

| Параметр | Создание (`post_create`) | Редактирование (`post_edit`) |
|---|---|---|
| URL | `/posts/create/` | `/posts/by-slug/<slug:post_slug>/edit/` |
| Имя маршрута | `post_create` | `post_edit` |
| Поиск объекта | не нужен | `post = get_object_or_404(Post, slug=post_slug)` |
| Форма на `GET` | `PostForm()` | `PostForm(instance=post)` |
| Форма на `POST` | `PostForm(request.POST, request.FILES)` | `PostForm(request.POST, request.FILES, instance=post)` |
| Что делает `form.save()` | `SQL INSERT` (новый пост) | `SQL UPDATE` (обновление поста) |
| Шаблон | `blog/post_form.html` | `blog/post_form.html` |

## 🔗 Куда вешать ссылки навигации

Ссылка «+ Новый пост» не требует аргументов маршрута, поэтому её можно смело ставить в общий каркас `base.html`.

```html
<!-- blog/templates/blog/base.html — фрагмент: ссылка в общей навигации -->
<a href="{% url 'post_create' %}">+ Новый пост</a>
```

Ссылка «Редактировать пост» требует аргумент `post.slug`, поэтому её ставим **только там, где в контексте действительно есть переменная `post`** — в `post_detail.html`.

```html
<!-- blog/templates/blog/post_detail.html — фрагмент: ссылка на правку поста -->
<a href="{% url 'post_edit' post.slug %}">Редактировать пост</a>
```

> [!warning] Ловушка `NoReverseMatch` в `base.html`
> Если случайно положить `{% url 'post_edit' post.slug %}` в `base.html`, на страницах без переменной `post` (например, на `/posts/` или `/posts/create/`) `post.slug` превратится в пустую строку `""` и страница упадёт с `NoReverseMatch: Reverse for 'post_edit' with arguments '('',)' not found`.

## 🧪 Чек-лист самопроверки после занятия

1. Создать новый пост с обложкой и несколькими тегами — он открывается на детальной странице, картинка видна.
2. Отредактировать заголовок этого поста, *не выбирая новый файл* — заголовок обновился, старая обложка осталась на месте.
3. Создать пост **без обложки** — лента `/posts/` и детальная страница открываются без ошибок (`{% if post.image %}`).
4. Попробовать создать пост с уже существующим `slug` — форма показывает ошибку валидации, база не падает с `IntegrityError`.

> [!tip] Не забудь про проверку изображений
> Следующим шагом в коммите `1fad930` добавлена проверка веса, реального формата и размеров обложки через Pillow — смотри [[64_image_validation_pillow]].
