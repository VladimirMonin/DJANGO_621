---
type: lesson
status: final
created: 2026-12-23
updated: 2026-12-29
tags: [django, python, 621, forms, templates, html]
summary: |
  Вывод формы в шаблоне через form.as_p и цикл по полям, отличие non_field_errors
  от field.errors и зачем добавлять атрибут novalidate при проверке валидации.
related: ["[[63_django_forms_basics]]", "[[63_custom_validation_clean]]", "[[63_form_errors_css_has]]"]
---

# Рендеринг формы в шаблоне и проверка с `novalidate`

## 🎯 Быстрый старт: `{{ form.as_p }}`

Самый быстрый способ вывести Django-форму на странице — вызвать готовый метод `as_p`. В коммите `9317d77` мы начали именно с него, чтобы сразу проверить работу `CommentForm` в браузере.

```html
<!-- blog/templates/blog/post_detail.html — снимок из коммита 9317d77 -->
<form method="post" class="comment-form" novalidate>
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit" class="button">Добавить комментарий</button>
</form>
```

`{{ form.as_p }}` оборачивает каждое поле в тег `<p>` (рядом есть и `{{ form.as_div }}`). Посмотрим в инспекторе браузера, какую именно HTML-разметку сгенерировал Django из нашего класса `CommentForm`.

![Инспектор браузера: разметка CommentForm через form.as_p с атрибутами maxlength, minlength, placeholder и required](../images/63_comment_form_inspector.webp)

На скриншоте хорошо видны теги `<label for="id_author_name">`, скрытый `csrfmiddlewaretoken`, а также атрибуты `maxlength="80"`, `minlength="2"`, `required` и `placeholder="Например: Морти"`, которые Django автоматически перенёс из `blog/forms.py`.

## 🛠️ Ручной цикл по полям (боевой вариант)

Когда нужен полный контроль над классами вёрстки и расположением ошибок, мы переходим от `{{ form.as_p }}` к циклу по полям. Так форма выглядела в коммите `8941264` — позже на занятии №64 этот блок переехал в общий инклюд `blog/templates/blog/form_include.html`.

```html
<!-- blog/templates/blog/post_detail.html — снимок из коммита 8941264 -->
<form method="post" class="comment-form" novalidate>
    {% csrf_token %}
    {% if form.non_field_errors %}
        <div class="error">{{ form.non_field_errors }}</div>
    {% endif %}
    {% for field in form %}
        <div class="comment-form__row">
            {{ field.label_tag }}
            {{ field }}
            {% if field.errors %}
                <div class="error">{{ field.errors }}</div>
            {% endif %}
        </div>
    {% endfor %}
    <button type="submit" class="button">Отправить</button>
</form>
```

Каждое свойство объекта `form` и поля `field` решает свою задачу:

| Выражение | Что выводит |
|---|---|
| `{{ form.non_field_errors }}` | общие ошибки всей формы (например, из метода `clean()`), не привязанные к одному полю |
| `{{ field.label_tag }}` | тег `<label for="...">` с текстом из `label` или `verbose_name` |
| `{{ field }}` | сам HTML-элемент ввода (`<input>`, `<textarea>`, `<select>` и т. д.) |
| `{{ field.errors }}` | список ошибок `<ul class="errorlist">` для конкретного поля |

## ⚠️ Зачем нужен атрибут `novalidate`

Поскольку Django автоматически добавляет полям HTML-атрибуты `required`, `minlength` и `maxlength`, браузер сам перехватывает отправку пустой или слишком короткой формы ещё **до** отправки POST-запроса. В итоге мы не видим ни серверную проверку Django, ни нашу стилизацию ошибок.

Атрибут `novalidate` на теге `<form>` отключает встроенные всплывающие подсказки браузера и позволяет запросу уйти на сервер, где отработают настоящие проверки Django.

> [!warning] Браузерная проверка — только удобство, а не защита
> Любой пользователь может открыть DevTools (`F12`), убрать `required` или `novalidate` за пару секунд и отправить произвольный запрос. Настоящей защитой всегда остаётся только **серверная валидация** в Django.

> [!tip] Когда что выбирать
> `{{ form.as_p }}` удобен для быстрого черновика и проверки идеи. Для чистового интерфейса всегда используйте цикл `{% for field in form %}` и не забывайте выводить **оба** блока ошибок — и `form.non_field_errors`, и `field.errors`.
