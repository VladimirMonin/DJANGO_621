---
type: lesson
status: final
created: 2026-12-28
updated: 2026-12-29
tags: [django, python, 621, forms, templates]
summary: |
  Вынос общей HTML-разметки формы в инклюд form_include.html: переиспользование
  на трёх страницах, передача form из контекста и локальных флагов submit_label
  и is_multipart через with.
related: ["[[63_form_rendering_and_novalidate]]", "[[64_comment_edit_initial]]", "[[64_modelform_postform]]"]
---

# Универсальный инклюд `form_include.html`

## 🎯 Зачем выносить разметку формы в отдельный файл

У нас в блоге один и тот же HTML-блок формы (CSRF-токен, `non_field_errors`, цикл по полям, вывод `field.errors`, кнопка отправки) нужен сразу на трёх страницах: создание комментария (`post_detail.html`), редактирование комментария (`comment_edit.html`) и создание или редактирование поста (`post_form.html`).

Вместо того чтобы копировать эти строки в каждый шаблон, мы выносим их один раз в `blog/templates/blog/form_include.html` — по принципу DRY (*Don't Repeat Yourself*, «не повторяй код»).

![Один шаблон form_include.html используется на трёх страницах: новый комментарий, правка комментария и пост с обложкой](../images/64_diagram_form_include_reuse.webp)

Теперь, если понадобится изменить общую разметку полей или оформление ошибок, правка в одном файле `form_include.html` сразу обновит все формы сайта.

## 🛠️ Код `blog/templates/blog/form_include.html`

Инклюд делает форму универсальной с помощью двух необязательных параметров: `is_multipart` включает `enctype="multipart/form-data"` для загрузки файлов, а `submit_label` задаёт текст кнопки (если не передан, сработает `default:"Отправить"`).

```html
<!-- blog/templates/blog/form_include.html -->
<form method="post"
      {% if is_multipart %}enctype="multipart/form-data"{% endif %}
      class="comment-form"
      novalidate>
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
    <button type="submit" class="button">{{ submit_label|default:"Отправить" }}</button>
</form>
```

## 📚 Как данные попадают внутрь инклюда

На схеме ниже показана связка между общим контекстом вьюшки и локальными параметрами тега `{% include ... with ... %}`.

![Как данные попадают в form_include.html: form из контекста вьюшки, submit_label и is_multipart из тега with](../images/64_diagram_form_include_context.webp)

Переменная **`form`** приходит автоматически из общего `context` родительского шаблона: инклюду не важно, `CommentForm` это или `PostForm`, лишь бы ключ в контексте назывался `"form"`. А локальные настройки **`submit_label`** и **`is_multipart`** можно передать либо из контекста вьюшки (как в `post_create` и `post_edit`), либо прямо в теге `with`.

> [!info] Приоритет переменных в `include ... with`
> Если одна и та же переменная передана и в `context` вьюшки, и через `with` в теге `{% include %}`, внутри инклюда победит значение из `with`.

## 🛠️ Подключение на трёх страницах

На странице поста инклюд выводит форму нового комментария с подписью кнопки «Отправить».

```html
<!-- blog/templates/blog/post_detail.html — фрагмент -->
{% include "blog/form_include.html" with submit_label="Отправить" %}
```

На странице редактирования комментария используется тот же инклюд.

```html
<!-- blog/templates/blog/comment_edit.html -->
{% extends "blog/base.html" %}
{% block title %}
    {{ post.title }}
{% endblock title %}
{% block content %}
    <h1>Редактирование комментария #{{ comment.id }}</h1>
    {% include "blog/form_include.html" with submit_label="Отправить" %}
{% endblock content %}
```

*Нюанс:* здесь в проекте сейчас оставлены `{{ post.title }}` и `submit_label="Отправить"`; при желании их можно заменить на `{{ page_title }}` и `submit_label="Сохранить изменения"`, чтобы заголовок вкладки и кнопка точнее отражали редактирование.

На странице создания и редактирования поста включаем `is_multipart=True`, а текст кнопки `submit_label` приходит из контекста вьюшки (`"Создать пост"` или `"Сохранить изменения"`).

```html
<!-- blog/templates/blog/post_form.html -->
{% extends "blog/base.html" %}
{% block title %}
    {{ page_title }}
{% endblock title %}
{% block content %}
    <h1>{{ page_title }}</h1>
    {% include "blog/form_include.html" with is_multipart=True %}
{% endblock content %}
```

> [!tip] Коротко запомнить
> Меняем разметку или классы ошибок в одном файле `form_include.html` — обновляются сразу все формы сайта. Флаг `is_multipart=True` включает `enctype="multipart/form-data"` только там, где загружаются файлы.
