---
type: lesson
status: final
created: 2026-12-23
updated: 2026-12-29
tags: [django, python, 621, forms, validation]
summary: |
  Первый класс формы CommentForm(forms.Form): создание blog/forms.py, описание
  полей и виджетов, разница между unbound- и bound-формой и работа с cleaned_data.
related: ["[[63_manual_comment_edit]]", "[[63_form_rendering_and_novalidate]]", "[[63_custom_validation_clean]]"]
---

# Первый класс формы `CommentForm(forms.Form)`

## 🎯 Зачем нужен `forms.Form`

Класс `forms.Form` забирает на себя четыре рутинные задачи сразу: генерирует HTML-поля с подписями и атрибутами, проверяет присланные данные на сервере через `is_valid()`, приводит значения к правильным типам Python в словаре `cleaned_data` и хранит ошибки вместе с уже введённым текстом пользователя при неудачной отправке.

На инфографике ниже видно, как один и тот же класс `CommentForm` работает в двух состояниях — пустом на `GET` и связанном с данными на `POST`.

![Схема работы классовой формы CommentForm: GET с пустой формой, POST со связанной формой, ветки True и False](../images/63_diagram_comment_form.webp)

Один класс формы полностью заменяет ручной разбор `request.POST`, самодельный словарь `errors` и ручную подстановку `value="..."` в шаблоне.

## 🛠️ Создание `blog/forms.py`

Выносим описание форм в отдельный файл приложения `blog/forms.py`. Ниже показан базовый вариант `CommentForm` из коммита `9317d77` — до добавления кастомных методов `clean_text()` и `clean()`.

```python
# blog/forms.py — базовое объявление CommentForm (коммит 9317d77)
from django import forms


class CommentForm(forms.Form):
    author_name = forms.CharField(
        label="Имя",
        min_length=2,
        max_length=80,
        widget=forms.TextInput(attrs={"placeholder": "Например: Морти"}),
    )
    text = forms.CharField(
        label="Комментарий",
        min_length=5,
        max_length=5000,
        widget=forms.Textarea(attrs={"placeholder": "Напишите комментарий", "rows": 5}),
    )
```

Разберём параметры поля в таблице:

| Параметр | За что отвечает |
|---|---|
| `label` | текст тега `<label>` рядом с полем ввода |
| `min_length` / `max_length` | проверка длины и в HTML-атрибутах браузера, и на сервере в Python |
| `widget` | какой HTML-тег отрисовать (`TextInput` → `<input type="text">`, `Textarea` → `<textarea>`) |
| `attrs` | дополнительные HTML-атрибуты (`placeholder`, `rows`, `class` и другие) |

## 📚 Два состояния формы: `unbound` и `bound`

Во вьюшке `post_detail` форма живёт в двух режимах в зависимости от HTTP-метода запроса. На `GET` мы создаём **несвязанную** (*unbound*) пустую форму, а на `POST` — **связанную** (*bound*), передавая внутрь `request.POST`.

```python
# blog/views.py — фрагмент из post_detail
if request.method == "POST":
    # Связываем форму с данными из запроса (bound form)
    form = CommentForm(request.POST)
    if form.is_valid():
        Comment.objects.create(
            post=post,
            author_name=form.cleaned_data["author_name"],
            text=form.cleaned_data["text"],
        )
        messages.success(request, "Комментарий добавлен!")
        return redirect("post_detail_by_slug", post_slug=post.slug)
else:
    # Пустая форма на GET-запросе (unbound form)
    form = CommentForm()
```

Если `form.is_valid()` вернул `False`, мы **не делаем редирект**: управление доходит до `return render(...)` с этой же `bound`-формой. Django сам подставит в поля то, что ввёл пользователь, и прикрепит сообщения об ошибках к нужным полям.

> [!info] Берите проверенные данные только из `form.cleaned_data`
> После успешного `form.is_valid()` не обращайтесь к сырому `request.POST`. В `form.cleaned_data` лежат уже очищенные и приведённые к типам Python значения — например, `IntegerField` превращает строку `"42"` в число `42`.

> [!tip] Короткая формула работы с формой
> `GET` → `CommentForm()` (пустая форма). `POST` → `CommentForm(request.POST)` → `if form.is_valid():` → `cleaned_data` → сохранение → PRG-редирект. При ошибке — тот же `render()` с той же переменной `form`.
