---
type: lesson
status: final
created: 2026-12-28
updated: 2026-12-29
tags: [django, python, 621, forms, views, crud]
summary: |
  Редактирование поста post_edit через PostForm(..., instance=post): как один
  аргумент заменяет initial и ручное сохранение полей, сохраняет старую обложку
  и превращает INSERT в UPDATE.
related: ["[[64_post_create_and_files]]", "[[64_crud_post_form_cheatsheet]]", "[[64_comment_edit_initial]]"]
---

# Редактирование поста (`post_edit`) через `instance=post`

## 🎯 Как работает `instance=post`

Главное преимущество `ModelForm` при редактировании — аргумент **`instance=post`**. Он полностью заменяет ручную сборку `initial={...}` и ручное копирование каждого поля из `cleaned_data` обратно в объект модели.

![Схема редактирования поста post_edit: поиск объекта, заполнение через instance=post на GET и UPDATE на POST](../images/64_diagram_post_edit_instance.webp)

Проще всего запомнить так: передали `instance=post` — обновляем существующую запись (`SQL UPDATE`); забыли передать — Django считает, что вы создаёте новую запись (`SQL INSERT`).

## 🛠️ Маршрут и вьюшка `post_edit`

Сначала добавляем маршрут в `config/urls.py`:

```python
# config/urls.py — фрагмент: маршрут редактирования поста
path("posts/by-slug/<slug:post_slug>/edit/", views.post_edit, name="post_edit"),
```

Затем реализуем вьюшку `post_edit` в `blog/views.py`:

```python
# blog/views.py — функция post_edit
def post_edit(request, post_slug):
    # Получаем пост или 404
    post = get_object_or_404(Post, slug=post_slug)

    # POST - пользователь прислал форму с изменениями
    if request.method == "POST":
        # Форма ModelForm - требует передать экземпляр-instance строчка из БД или же экземпляр класса Post, чтобы его отредактировать и сохранить
        form = PostForm(request.POST, request.FILES, instance=post)
        # Проверка данных
        if form.is_valid():
            post = form.save()  # Сохраняем изменения в базу данных
            messages.success(request, "Пост обновлён!")
            return redirect("post_detail_by_slug", post_slug=post.slug)
    # GET - пользователь хочет увидеть форму редактирования
    else:
        # Передаём в форму начальные значения из объекта post
        form = PostForm(instance=post)

    context = {
        "form": form,
        "post": post,
        "page_title": f"Редактирование: {post.title}",
        "submit_label": "Сохранить изменения",
    }
    return render(request, "blog/post_form.html", context)
```

## 📚 Что делает `instance=post` на каждом шаге

- **На `GET` (`PostForm(instance=post)`):** Django сам читает объект `post` и заполняет все 9 полей формы — заголовок, слаг, текст, выбранную категорию, отмеченные чекбоксы тегов и ссылку на текущую обложку.
- **На `POST` (`PostForm(request.POST, request.FILES, instance=post)`):** при проверке уникальности `slug` Django понимает, что этот слаг принадлежит *этому же посту*, и не ругается на самого себя; вызов `form.save()` делает `SQL UPDATE` вместо `INSERT`; а если пользователь поменял только заголовок и не выбирал новый файл, старая обложка остаётся на месте.

> [!warning] Забыли `instance=post` на `POST`?
> Если передать `instance=post` только на `GET`, а на `POST` вызвать `PostForm(request.POST, request.FILES)`, форма попытается создать **новый** пост и упадёт на ошибке уникальности `slug` (или сделает дубль, если слаг поменяли).

## 📊 Сравнение: `CommentForm` против `PostForm`

| Задача | `forms.Form` (`comment_edit`) | `forms.ModelForm` (`post_edit`) |
|---|---|---|
| Заполнить форму на `GET` | Вручную: `initial={"author_name": ..., "text": ...}` | Одной строкой: `PostForm(instance=post)` |
| Сохранить на `POST` | Вручную переложить поля и вызвать `comment.save()` | Одной строкой: `post = form.save()` |
| Обновить M2M-теги и файл | Писать руками | Из коробки внутри `form.save()` |

> [!tip] Единый шаблон с `post_create`
> `post_edit` отдаёт тот же шаблон `blog/post_form.html` с `is_multipart=True` — отличаются только наличие `instance=post`, `page_title` и `submit_label`.
