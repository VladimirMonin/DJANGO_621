---
type: lesson
status: final
created: 2026-12-28
updated: 2026-12-29
tags: [django, python, 621, forms, views, crud]
summary: |
  Перевод редактирования комментария comment_edit на CommentForm с передачей
  начальных значений через initial={...} и мостик к ModelForm.
related: ["[[63_manual_comment_edit]]", "[[63_django_forms_basics]]", "[[64_universal_form_include]]", "[[64_modelform_postform]]"]
---

# Перевод `comment_edit` на `CommentForm(..., initial=...)`

## 🎯 Закрываем хвост 63-го занятия

На 63-м занятии мы перевели создание комментария в `post_detail` на `CommentForm`, а редактирование (`comment_edit`) пока оставалось ручным. Теперь переводим `comment_edit` на тот же класс `CommentForm`, чтобы избавиться от ручного словаря `errors` и сразу включить все правила валидации.

На схеме ниже показан полный цикл обновления комментария через `forms.Form` с предзаполнением `initial` и ручным сохранением изменений в базе.

![Схема обновления комментария через CommentForm: GET с initial, POST с валидацией, ручная перезапись полей и мостик к ModelForm](../images/64_diagram_comment_edit_form.webp)

Важная деталь здесь в самом конце схемы: даже с классом `forms.Form` поля всё ещё приходится перекладывать вручную — сначала из объекта в `initial`, а потом из `cleaned_data` обратно в объект `comment`.

## 🛠️ Как предзаполнить `forms.Form` через `initial`

У обычного `forms.Form` нет прямой связи с базой данных, поэтому на `GET`-запросе мы передаём стартовые значения полей словарём `initial={...}`.

```python
# blog/views.py — функция comment_edit
def comment_edit(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)

    # POST - пользователь прислал форму с изменениями
    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            comment.author_name = form.cleaned_data["author_name"]
            comment.text = form.cleaned_data["text"]
            comment.save()

            # Сообщение об успехе через messages framework
            messages.success(request, "Комментарий успешно обновлён!")
            return redirect("post_detail_by_slug", post_slug=comment.post.slug)
    # GET - пользователь хочет увидеть форму редактирования
    else:
        # Передаём в форму начальные значения из объекта comment
        form = CommentForm(
            initial={"author_name": comment.author_name, "text": comment.text}
        )

    context = {
        "form": form,
        "comment": comment,
        "page_title": f"Редактирование комментария к посту #{comment.post.id}",
    }
    return render(request, "blog/comment_edit.html", context)
```

После этого в редактировании комментария автоматически заработали все проверки из `CommentForm`: ограничения `min_length`, фильтр стоп-слов в `clean_text()` и проверка совпадения имени и текста в `clean()`. А ручной словарь `errors = {}` и разбор `request.POST.get(...)` исчезли целиком.

## ⚠️ Типичные ошибки при переносе

1. **Съехавшие отступы у `else:`, `context` и `return render(...)`:** если они случайно окажутся внутри `if request.method == "POST":`, на `GET`-запросе вьюшка дойдёт до конца без `return` и упадёт с `ValueError: The view ... didn't return an HttpResponse object. It returned None instead.`
2. **Забытые кавычки у ключей в словаре `initial`:** запись `initial={"author_name": comment.author_name, text: comment.text}` вызовет `NameError` — ключ обязан быть строкой `"text"`.

> [!warning] Ключи в `initial` — только строки
> Имя ключа в `initial={...}` должно в точности совпадать с именем поля класса `CommentForm` (`"author_name"` и `"text"`).

## 🔗 Мостик к `ModelForm`

Даже с `forms.Form` мы всё ещё вручную копируем значения туда (`initial={...}`) и обратно (`comment.author_name = ...`, `comment.save()`). Для двух полей это терпимо, но для модели `Post` с 9 полями и связями `ManyToMany` неудобно — там уже нужен `forms.ModelForm`.

> [!tip] Дальше по цепочке
> Сначала уберём дублирование HTML-кода форм с помощью общего инклюда [[64_universal_form_include]], а потом перейдём к [[64_modelform_postform]].
