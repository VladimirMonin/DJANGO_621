---
type: lesson
status: final
created: 2026-12-28
updated: 2026-12-29
tags: [django, python, 621, forms, views, uploads]
summary: |
  Создание нового поста через post_create и ModelForm: маршрут в urls.py,
  жизненный цикл GET/POST, сохранение поста, обложки и тегов одним form.save(),
  и почему для файлов нужны одновременно enctype и request.FILES.
related: ["[[64_modelform_postform]]", "[[64_post_edit_instance]]", "[[64_crud_post_form_cheatsheet]]", "[[64_image_validation_pillow]]"]
---

# Создание поста (`post_create`) и загрузка обложки (`request.FILES`)

## 🎯 Жизненный цикл `post_create` на `GET` и `POST`

Задача вьюшки `post_create` — отдать пустую форму `PostForm` на `GET`, принять текст вместе с файлом обложки на `POST`, проверить данные и сохранить новую запись в базу вместе с файлом и тегами.

![Схема создания поста post_create: пустая форма на GET, проверка с request.FILES на POST, save и редирект](../images/64_diagram_post_create_flow.webp)

Без аргумента `instance` вызов `form.save()` всегда создаёт новую строку в таблице (`SQL INSERT`), а `messages.success` плюс редирект реализуют паттерн PRG, чтобы нажатие `F5` не создавало дубль поста.

## 🛠️ Маршрут в `config/urls.py`

Добавляем маршрут создания поста:

```python
# config/urls.py — фрагмент: маршрут создания поста
path("posts/create/", views.post_create, name="post_create"),
```

> [!warning] Ловушка порядка маршрутов
> В текущем `config/urls.py` соседние маршруты имеют вид `posts/<int:post_id>/` и `posts/by-slug/<slug:post_slug>/`, поэтому `posts/create/` с ними не конфликтует. Но если у вас есть маршрут вида `posts/<slug:post_slug>/` без префикса `by-slug/`, ставьте `posts/create/` **строго выше** него — иначе слово `create` попадёт под `<slug:...>`, и Django начнёт искать пост со слагом `"create"` и вернёт `404`.

## 🛠️ Вьюшка `post_create` в `blog/views.py`

Обрати внимание, что в `PostForm` на ветке `POST` передаются сразу два словаря — `request.POST` и `request.FILES`.

```python
# blog/views.py — функция post_create
def post_create(request):
    # POST - пользователь прислал форму с данными
    if request.method == "POST":
        # Создали форму и отдали туда данные
        form = PostForm(request.POST, request.FILES)

        # Запустили проверку формы
        if form.is_valid():
            post = form.save()  # Сохраняем объект в базу данных
            messages.success(request, "Пост успешно создан!")
            return redirect("post_detail_by_slug", post_slug=post.slug)

    # GET - пользователь хочет увидеть пустую форму
    else:
        form = PostForm()

    context = {
        "form": form,
        "page_title": "Создание нового поста",
        "submit_label": "Создать пост",
    }

    return render(request, "blog/post_form.html", context)
```

Один вызов `post = form.save()` выполняет сразу три действия:

1. Создаёт строку в таблице `blog_post` (`SQL INSERT`).
2. Сохраняет файл обложки на диск в `media/posts/` (по `upload_to="posts/"`).
3. Записывает выбранные теги в связующую таблицу `ManyToMany`.

## 📚 Как работает загрузка файлов (`enctype` и `request.FILES`)

Чтобы байты картинки реально дошли от браузера до папки `media/posts/`, должны совпасть два условия: в HTML-форме включён `enctype="multipart/form-data"`, а во вьюшке переданы и `request.POST`, и `request.FILES`.

![Путь обложки от браузера до диска и БД: enctype="multipart/form-data", request.FILES и сохранение в media/posts/](../images/64_diagram_enctype_and_files.webp)

Текстовые поля (`title`, `slug`, `text`) приезжают в `request.POST`, а сам файл обложки — строго в `request.FILES`. На диске сохраняется файл (`media/posts/...`), а в колонке `Post.image` в базе пишется только путь к нему.

> [!warning] Тихая пропажа картинки
> Если забыть `enctype="multipart/form-data"` в HTML (у нас его включает `is_multipart=True` в `form_include.html`) или не передать `request.FILES` во вьюшке, Django **не выдаст ошибку**, потому что поле `image` необязательное (`blank=True`). Текст сохранится, а обложка тихо пропадёт.
