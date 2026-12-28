---
type: lesson
status: final
created: 2026-12-23
updated: 2026-12-29
tags: [django, python, 621, forms, validation]
summary: |
  Кастомная валидация в CommentForm: метод clean_text() для проверки одного поля
  на спам-слова, общий метод clean() для проверки связки полей и порядок конвейера
  внутри form.is_valid().
related: ["[[63_django_forms_basics]]", "[[63_form_rendering_and_novalidate]]", "[[63_form_errors_css_has]]"]
---

# Кастомная валидация: `clean_<field>()` и `clean()`

## 🎯 Конвейер проверок внутри `form.is_valid()`

Встроенных параметров `min_length` и `max_length` хватает только для базовой проверки длины. Когда нужна своя бизнес-логика — отфильтровать спам-слова или сравнить два поля между собой — в класс формы добавляют методы `clean_<имя_поля>()` и общий `clean()`. Оба запускаются автоматически при вызове `form.is_valid()`.

На схеме ниже показан пошаговый путь данных от сырого `request.POST` до чистого словаря `cleaned_data`.

![Конвейер валидации внутри form.is_valid(): правила полей, clean_<поле>(), clean() и итог cleaned_data](../images/63_diagram_validation_pipeline.webp)

Сначала Django проверяет типы и ограничения самих полей, затем запускает индивидуальные методы `clean_<поле>()` для полей, прошедших первый шаг, и только потом вызывает общий `clean()` для проверки связок полей. Если на любом шаге выброшен `forms.ValidationError`, `is_valid()` вернёт `False`.

## 🛠️ Проверка одного поля — `clean_text()`

Имя метода строится строго по шаблону `clean_` + имя поля формы (для `text` — это `clean_text`). В нашем `CommentForm` этот метод отсекает пустые комментарии, короткий текст и спам-слова.

```python
# blog/forms.py — фрагмент: метод clean_text() в CommentForm
    def clean_text(self):
        text = self.cleaned_data.get("text", "").strip()
        if not text:
            raise forms.ValidationError("Комментарий не может быть пустым.")

        if len(text) < 5:
            raise forms.ValidationError(
                "Комментарий должен содержать не менее 5 символов."
            )

        spam_words = ["три топора", "фриспины", "джойказино"]

        text_lower = text.lower()
        for spam_word in spam_words:
            if spam_word in text_lower:
                raise forms.ValidationError("Комментарий содержит запрещенные слова.")

        return text
```

Ошибка из `clean_text()` попадает в `{{ field.errors }}` конкретного поля «Комментарий». Вот как это выглядит на странице после отправки слова «джойказино» (скриншот сделан до подключения стилей `.errorlist` из следующей заметки).

![Ошибка поля CommentForm из clean_text(): под полем Комментарий выведено сообщение о запрещённых словах](../images/63_comment_field_error_spam.webp)

Обрати внимание, что введённое имя «Чебурек» и текст «джойказино» сохранились в полях формы — пользователю не приходится набирать всё заново.

> [!warning] Главная ловушка `clean_<field>()` — забытый `return`
> Если не написать `return text` в конце метода, Python вернёт `None`, и в `form.cleaned_data["text"]` попадёт `None` вместо текста комментария.

## 🛠️ Проверка связки полей — `clean()`

Когда правило зависит сразу от двух и более полей — например, запретить комментарий, текст которого полностью совпадает с именем автора, — переопределяем общий метод `clean(self)`.

```python
# blog/forms.py — фрагмент: метод clean() в CommentForm
    def clean(self):
        # Вызываем метод clean() родительского класса для выполнения стандартной валидации
        cleaned_data = super().clean()

        # Добываем данные из полей
        author_name = cleaned_data.get("author_name", "").strip()
        text = cleaned_data.get("text", "").strip()

        # Проверяем что человек не ВВЕЛ одинаковые значения в обоих полях
        if author_name and text and author_name.lower() == text.lower():
            raise forms.ValidationError(
                "Имя автора и текст комментария не могут быть одинаковыми."
            )

        return cleaned_data
```

Ошибка из `clean()` не принадлежит конкретному полю, поэтому Django помещает её в `{{ form.non_field_errors }}` над формой. На скриншоте ниже — результат отправки имени «Чебурек» и такого же текста комментария.

![Общая ошибка формы CommentForm из clean(): над полями выведено сообщение о совпадении имени автора и текста](../images/63_comment_non_field_error.webp)

Поля здесь читаются именно через `.get()`, потому что одно из них могло не пройти проверку на предыдущем шаге и отсутствовать в `cleaned_data`.

> [!tip] Как быстро выбрать нужный метод
> Нужно проверить **одно поле** → `clean_<field>(self)` + обязательный `return value`. Нужно сравнить **несколько полей** → `clean(self)` + `super().clean()` + `.get()` + `return cleaned_data`.
