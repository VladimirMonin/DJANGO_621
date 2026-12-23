---
type: lesson
status: final
created: 2026-12-21
updated: 2026-12-21
tags: [django, python, 621, messages, redirect]
summary: |
  Django messages: одноразовые уведомления после редиректа — настройки,
  messages.success во вью, вывод в base.html, уровни и теги, почему сообщение
  исчезает после первого показа.
related: ["[[62_prg_and_f5]]", "[[62_comment_practice]]"]
---

# Django messages: одноразовые уведомления

После паттерна PRG браузер открывает страницу поста новым GET-запросом. И вот незадача: показать «Комментарий добавлен!» нужно, а сохранять его негде — страница рендерится заново. Для этого в Django есть фреймворк **messages**: сообщение кладётся во вью, а шаблон показывает его на следующей странице один раз.

## 📚 Что уже подключено в настройках

Система сообщений состоит из трёх частей: приложение, middleware и контекст-процессор. Все три строки в `config/settings.py` уже были — сообщения работают из коробки.

```python
# config/settings.py — фрагмент: приложение сообщений
INSTALLED_APPS = [
    ...
    'django.contrib.messages',
    ...
]
```

```python
# config/settings.py — фрагмент: middleware сообщений
MIDDLEWARE = [
    ...
    'django.contrib.messages.middleware.MessageMiddleware',
    ...
]
```

```python
# config/settings.py — фрагмент: контекст-процессор сообщений
TEMPLATES = [
    {
        ...
        'OPTIONS': {
            'context_processors': [
                ...
                'django.contrib.messages.context_processors.messages',
                ...
            ],
        },
    },
]
```

`django.contrib.messages` в `INSTALLED_APPS` добавляет хранилище и теги; `MessageMiddleware` подключает сообщения к каждому запросу; контекст-процессор отдаёт их в шаблон под именем `messages`. Отдельную настройку нам добавлять не пришлось — эти строки были в проекте с самого начала.

## 🛠️ Вызов во вью: messages.success

Сначала импорт:

```python
# blog/views.py — фрагмент импортов
from django.contrib import messages
```

Затем сообщение в успешной ветке `post_detail` — перед редиректом:

```python
# blog/views.py — фрагмент post_detail: успешный POST
        if not errors:
            Comment.objects.create(post=post, author_name=author_name, text=text)
            messages.success(request, "Комментарий добавлен!")
            return redirect("post_detail_by_slug", post_slug=post.slug)
```

`messages.success(request, "Комментарий добавлен!")` — первый аргумент обязателен: именно из `request` фреймворк знает, куда привязать сообщение. После вызова сообщение едет с редиректом: браузер получает 302, открывает страницу поста обычным GET, и вот там контекст-процессор достаёт сообщение из хранилища и отдаёт в шаблон.

## 🛠️ Вывод в base.html

Блок вывода — в базовом шаблоне, сразу после `<nav>` и перед `{% block content %}`:

```html
<!-- blog/templates/blog/base.html — фрагмент -->
            {% if messages %}
                <ul class="messages">
                    {% for message in messages %}
                        <li class="message message--{{ message.tags }}">{{ message }}</li>
                    {% endfor %}
                </ul>
            {% endif %}
```

`{% if messages %}` — потому что список пустой на обычных страницах, и пустой `<ul>` в разметке не нужен. `message` — сам текст; `message.tags` — уровень сообщения строкой (`success`, `error` и т. д.), из неё получается CSS-класс `message--success`. Блок в `base.html` — общий: уведомления заработают на всех страницах наследуемых от базы.

## 📚 Уровни и теги сообщений

Уровень задаёт метод, а `message.tags` отдаёт его в шаблон. Пять стандартных методов:

| Метод | Тег | Когда использовать |
|---|---|---|
| `messages.success(request, "Комментарий добавлен!")` | `success` | действие прошло: запись создана |
| `messages.error(request, "...")` | `error` | операция не удалась |
| `messages.warning(request, "...")` | `warning` | предупреждение |
| `messages.info(request, "...")` | `info` | просто информация |
| `messages.debug(request, "...")` | `debug` | отладочные сообщения |

Стили для плашек лежат в `blog.css`:

```css
/* blog/static/blog/css/blog.css — фрагмент: стили сообщений */
.messages {
  display: grid;
  gap: 8px;
  margin: 0 0 18px;
  padding: 0;
  list-style: none;
}

.message {
  padding: 12px 16px;
  border: 1px solid var(--accent-border);
  border-radius: var(--radius-sm);
  background: var(--accent-soft);
  color: var(--accent-hover);
  font-weight: 600;
}

.message--error {
  border-color: #f3c4bf;
  background: #fdecea;
  color: #b42318;
}
```

Базовый `.message` — зелёная плашка (наш `success`), `.message--error` — красная. Новые уровни добавляются такими же классами `message--<тег>`.

## 📚 Почему сообщение живёт один показ

Сообщение хранится не в странице, а в хранилище, привязанном к браузеру (по умолчанию — cookie, с резервом в session). При следующем запросе контекст-процессор `messages` читает список и помечает сообщения использованными, поэтому в шаблоне они появляются один раз. После показа и второго F5 плашки уже нет — `{% if messages %}` пуст.

Именно поэтому система сообщений дружит с PRG: сообщение переживает ровно один редирект и показывается на новом GET-запросе. В нижней полосе инфографики про PRG так и написано: «messages живут ровно 1 редирект — стираются после первого показа» ([[62_prg_and_f5]]).

> [!note] Одно сообщение — один показ
> Это не баг, а задумка: уведомление «Комментарий добавлен!» не должно висеть на странице вечно. Если вернуться на страницу позже, плашки уже не будет.

## ⚠️ Ловушки

**В шаблоне нет блока `{% if messages %}`.** Сообщение создано и даже прочитано контекст-процессором при следующем рендере, но на экране его нет — выводить некуда. Проверяйте, что блок есть в `base.html`.

**Вернуть `render` вместо `redirect`.** Сообщение покажется сразу — но вернётся ловушка F5 с дублями (`[[62_prg_and_f5]]`). Сообщение и редирект работают в паре.

**Два списка `messages` в одном шаблоне.** Второй блок окажется пустым: сообщения одноразовые, первый же вывод их забирает.

> [!warning] Не путайте messages с ошибками формы
> Ошибки валидации (`errors["text"] = "Напишите комментарий"`) — это наши обычные данные в контексте, они живут до успешного ввода и показываются рядом с полем. `messages` — одноразовые уведомления о результате действия, они едут через редирект.

## 🔗 Что дальше

На этом форма комментария собрана целиком: теория ([[62_get_vs_post]], [[62_csrf_protection]], [[62_html_form_theory]]), практика ([[62_comment_practice]]) и защита от дублей ([[62_prg_and_f5]]). На следующем занятии ту же форму перепишем на `CommentForm(forms.Form)` — автоматическую форму Django: она сама отрисует поля, проверит данные и вернёт ошибки.
