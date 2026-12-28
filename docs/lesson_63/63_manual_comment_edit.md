---
type: lesson
status: final
created: 2026-12-23
updated: 2026-12-29
tags: [django, python, 621, forms, views, crud]
summary: |
  Ручное редактирование комментария без Django Forms (comment_edit): маршрут,
  вьюшка с ручным словарём errors и четыре главные боли такого подхода.
related: ["[[62_comment_practice]]", "[[63_django_forms_basics]]", "[[64_comment_edit_initial]]"]
---

# Ручное редактирование комментария и боли ручных форм

## 🎯 Зачем мы сначала сделали это руками

На 62-м занятии мы собрали ручную POST-форму создания комментария в `post_detail`. В начале 63-го занятия мы закрепили механику на задаче **редактирования существующего комментария** (`comment_edit`) — чтобы на практике увидеть, почему при росте числа полей ручная обработка форм превращается в рутину и источник багов.

На схеме ниже показаны три шага ручного обновления комментария и места, где чаще всего прячутся ошибки.

![Схема ручного обновления комментария comment_edit: GET, POST и главные боли ручного подхода](../images/63_diagram_manual_comment_edit.webp)

Схема хорошо подчёркивает главный вывод урока: даже для двух полей приходится вручную доставать объект, класть значения в контекст, вести словарь `errors`, следить за его инициализацией и дублировать логику между созданием и правкой.

## 🛠️ Маршрут и вьюшка (ручной вариант)

Ниже показан исходный ручной вариант из коммита `b81f81e` — позже на занятии №64 эта же вьюшка переведена на класс `CommentForm`. Сначала регистрируем маршрут в `config/urls.py`.

```python
# config/urls.py — фрагмент: маршрут редактирования комментария
path("comments/<int:comment_id>/edit/", views.comment_edit, name="comment_edit"),
```

Во вьюшке `comment_edit` нам приходится самим разделять ветки `GET` и `POST`, вручную забирать строки через `request.POST.get(...).strip()`, проверять заполненность полей и собирать словарь ошибок `errors`.

```python
# blog/views.py — снимок из коммита b81f81e (до перевода на CommentForm)
def comment_edit(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    errors = {}

    if request.method == "GET":
        author_name = comment.author_name
        text = comment.text

    elif request.method == "POST":
        author_name = request.POST.get("author_name", "").strip()
        text = request.POST.get("text", "").strip()

        if not author_name:
            errors["author_name"] = "Укажите имя"
        if not text:
            errors["text"] = "Напишите комментарий"

        if not errors:
            comment.author_name = author_name
            comment.text = text
            comment.save()

            messages.success(request, "Комментарий обновлён!")
            return redirect("post_detail_by_slug", post_slug=comment.post.slug)

    context = {
        "comment": comment,
        "page_title": f"Редактирование комментария #{comment.id}",
        "author_name": author_name,
        "text": text,
        "errors": errors,
    }
    return render(request, "blog/comment_edit.html", context)
```

В карточке комментария на странице поста добавляем ссылку на редактирование, передавая `comment.id`.

```html
<!-- blog/templates/blog/post_detail.html — фрагмент: ссылка на редактирование -->
<a href="{% url "comment_edit" comment.id %}">Редактировать</a>
```

## ⚠️ Четыре главные боли ручного подхода

Когда форма пишется вручную без `django.forms`, проблемы вылезают почти сразу:

1. **Ручной разбор и чистка данных:** для каждого поля приходится писать `request.POST.get(...).strip()` и самостоятельно приводить типы (`int`, даты, булевы значения).
2. **Словарь `errors` и возврат введённых значений:** нужно не забыть пробросить обратно в шаблон и ошибки, и уже введённые пользователем данные, чтобы форма не очистилась после неудачной отправки.
3. **Хрупкость кода и типичные ошибки:** легко словить `UnboundLocalError`, если объявить `errors = {}` только внутри `POST`, или случайно перезаписать словарь строкой `errors = {"text": "..."}` вместо `errors["text"] = "..."`, потеряв ошибку первого поля.
4. **Дублирование разметки:** HTML-инпуты, теги `<label>` и блоки вывода ошибок приходится верстать и поддерживать вручную для каждой страницы.

> [!warning] Не объявляйте `errors = {}` только внутри ветки `POST`
> Если забыть создать пустой словарь до `if request.method == "GET"`, при обычном открытии страницы контекст обратится к несуществующей переменной и Django упадёт с `UnboundLocalError`.

## 🔗 Итог

Даже на двух полях (`author_name` и `text`) ручная обработка занимает десятки строк кода и требует постоянной внимательности. На модели `Post` с 9 полями и связями этот подход не масштабируется — для этого в Django существуют классы `forms.Form` и `forms.ModelForm`.

> [!tip] Следующий шаг
> Переходим к первому классу формы в `blog/forms.py` — смотри заметку [[63_django_forms_basics]].
