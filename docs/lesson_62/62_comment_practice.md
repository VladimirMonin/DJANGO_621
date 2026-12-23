---
type: lesson
status: final
created: 2026-12-21
updated: 2026-12-21
tags: [django, python, 621, models, forms, migrations, views]
summary: |
  Практика урока: модель Comment и миграция 0007, регистрация в админке, форма
  комментария в post_detail, приём request.POST, ошибки с возвратом ввода,
  счётчик и пустое состояние, стили формы.
related: ["[[62_html_form_theory]]", "[[62_csrf_protection]]", "[[62_prg_and_f5]]", "[[62_django_messages]]"]
---

# Практика: модель Comment, миграция и форма комментария

Теперь от абстрактной формы — к рабочей. Собираем форму комментария под постом по шагам: модель, миграция, админка, форма с токеном, приём `POST` во вью, ошибки и возврат введённого текста.

## 📚 Модель Comment

```python
# blog/models.py
class Comment(models.Model):
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name="comments",
        verbose_name="Пост",
    )
    author_name = models.CharField(verbose_name="Имя", max_length=80)
    text = models.TextField(verbose_name="Комментарий")
    created_at = models.DateTimeField(verbose_name="Создан", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Комментарий"
        verbose_name_plural = "Комментарии"

    def __str__(self):
        return f"{self.author_name}: {self.text[:30]}"
```

Разбираем поля. `post` — `ForeignKey` на `Post`: у поста много комментариев, у комментария один пост. `on_delete=models.CASCADE` — удалили пост, вместе с ним из базы ушли его комментарии. `related_name="comments"` даёт обратную связь: теперь у объекта поста можно взять `post.comments.all()` — так же как `post.tags.all()`. `author_name` — короткое имя, `text` — сам комментарий. `created_at` с `auto_now_add=True` заполняется сам при создании. `ordering = ["-created_at"]` — свежие сверху, поэтому в шаблоне сортировать не нужно. `__str__` показывает запись в админке как «Имя: начало текста».

## 🛠️ Миграция и админка

```bash
# команда в корне проекта
uv run python manage.py makemigrations
uv run python manage.py migrate
```

`makemigrations` создаёт файл миграции `0007_comment.py`, `migrate` — таблицу `blog_comment` в базе. После этого комментарии регистрируем в админке:

```python
# blog/admin.py — фрагмент: импорт и регистрация Comment
from .models import Category, Post, Tag, Comment

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("id", "author_name", "text", "post", "created_at")
    search_fields = ("author_name", "text")
```

В таблице комментариев видно, к какому посту он относится (`post`), а поиск ищет по имени автора и тексту. Заходим в админку любого поста — под полями поста появился блок «Комментарии».

## 🛠️ Форма на странице поста

В шаблоне `post_detail.html` под текстом поста появляется список комментариев и форма. Классы `comments`, `comment`, `comment-form` нужны для стилей; кнопка использует уже готовый класс `.button`.

```html
<!-- blog/templates/blog/post_detail.html — фрагмент: список комментариев и форма -->
<h2>Комментарии ({{ comments|length }})</h2>
<div class="comments">
    {% for comment in comments %}
        <article class="comment">
            <p class="comment__meta">{{ comment.author_name }} · {{ comment.created_at }}</p>
            <div class="comment__text">{{ comment.text|linebreaks }}</div>
        </article>
    {% empty %}
        <p class="empty-state">Пока нет комментариев — станьте первым.</p>
    {% endfor %}
</div>

<form method="post" class="comment-form">
    {% csrf_token %}
    <div class="comment-form__row">
        <label for="id_author_name">Имя</label>
        <input id="id_author_name"
               name="author_name"
               type="text"
               value="{{ author_name }}">
        {% if errors.author_name %}<p class="error">{{ errors.author_name }}</p>{% endif %}
    </div>
    <div class="comment-form__row">
        <label for="id_text">Комментарий</label>
        <textarea id="id_text" name="text">{{ text }}</textarea>
        {% if errors.text %}<p class="error">{{ errors.text }}</p>{% endif %}
    </div>
    <button type="submit" class="button">Добавить комментарий</button>
</form>
```

По частям. `{{ comments|length }}` — счётчик комментариев в заголовке. Цикл `{% for comment in comments %}` выводит карточки, а `{% empty %}` срабатывает на пустом списке: «Пока нет комментариев — станьте первым». В форме обязательны `method="post"` и `{% csrf_token %}`; `action` не пишем — форма уйдёт на текущий адрес поста. Поля называются `author_name` и `text` — ровно те же имена вью будет читать из `request.POST`. `value="{{ author_name }}"` возвращает имя после ошибки, `<textarea ...>{{ text }}</textarea>` — текст (внутри тегов без отступов, иначе пробелы попадут в комментарий). `{% if errors.text %}` рисует ошибку рядом со своим полем.

## 🧪 Приём POST во вью

Сначала импорты:

```python
# blog/views.py — фрагмент импортов
from django.contrib import messages
from django.shortcuts import get_object_or_404, render, redirect

from .models import Category, Post, Comment
```

Теперь сама обработка формы в `post_detail`. Она начинается после того, как пост найден по `id` или по `slug`.

```python
# blog/views.py — фрагмент post_detail: приём POST
    if request.method == "POST":
        author_name = request.POST.get("author_name", "").strip()
        text = request.POST.get("text", "").strip()

        if not author_name:
            errors["author_name"] = "Укажите имя"
        if not text:
            errors["text"] = "Напишите комментарий"

        if not errors:
            Comment.objects.create(post=post, author_name=author_name, text=text)
            messages.success(request, "Комментарий добавлен!")
            return redirect("post_detail_by_slug", post_slug=post.slug)
```

`request.POST` — словарь полей, пришедших в теле запроса (ключи — `name` из формы). `get("author_name", "")` вернёт пустую строку, если поля нет, а `.strip()` срежет пробелы по краям — имя из одних пробелов тоже станет пустым. Дальше две проверки: пустое имя и пустой текст кладут сообщения в словарь `errors`. Если словарь пуст — создаём комментарий через `Comment.objects.create(...)` с привязкой к посту, кладём сообщение и делаем `redirect` на страницу поста (про PRG и сообщения — следующие заметки).

Счётчик просмотров считает только GET:

```python
# blog/views.py — фрагмент post_detail: просмотр только на GET
    if request.method == "GET":
        # Увеличиваем счетчик просмотров через F-выражение, чтобы избежать гонки при параллельных запросах
        Post.objects.filter(pk=post.pk).update(views=F("views") + 1)

        # Обновляем объект post из базы данных, чтобы получить актуальное значение поля views
        post.refresh_from_db(fields=["views"])
```

И общий контекст, который собирается и для GET, и для POST с ошибками:

```python
# blog/views.py — фрагмент post_detail: контекст
    context = {
        "post": post,
        "categories": Category.objects.all(),
        "page_title": post.title,
        "author_name": author_name,
        "text": text,
        "errors": errors,
        "comments": post.comments.all().order_by("-created_at"),  # последние сверху
    }

    return render(request, "blog/post_detail.html", context)
```

`author_name`, `text` и `errors` нужны шаблону, чтобы вернуть ввод и показать ошибки. `comments` — список для вывода под постом. `categories` остался с прошлых занятий: `post_detail.html` его не использует, но и не мешает. `order_by("-created_at")` дублирует `ordering` из `Meta` модели — можно и не писать.

## 🖼️ Три ветки post_detail на схеме

Одна функция `post_detail` обслуживает три разные ситуации: обычное открытие страницы, POST с ошибкой в форме и успешный POST.

![Инфографика «Три ветки одной функции post_detail»: обычный GET накручивает просмотр и рендерит страницу, POST с ошибкой не накручивает просмотр и возвращает ввод с ошибками, валидный POST сохраняет комментарий, кладёт сообщение и делает redirect](../images/62_diagram_post_detail_lifecycle.webp)

Слева — GET: просмотр +1, пустые поля формы, `render`. В центре — POST с ошибкой: просмотры не накручиваются, введённые `author_name` и `text` возвращаются, `render` с ошибками рядом с полями. Справа — валидный POST: `Comment.objects.create(...)`, `messages.success(...)`, `redirect('post_detail_by_slug')` — перенаправление 302. В нижней строке — три правила: `F('views') + 1` только в GET; ошибка POST → `render` с введённым текстом; успех POST → `redirect`.

## 📚 Ошибки и возврат ввода

Проверка пустой формы: обе ошибки на месте, имя и текст остаются в полях.

```text
POST author_name=""  text=""  →  200, «Укажите имя» и «Напишите комментарий», запись в базе не создана
```

Как это устроено: `errors` — обычный словарь, шаблон смотрит в него через `{% if errors.author_name %}` и печатает текст под нужным полем. Атрибут `value="{{ author_name }}"` и содержимое `<textarea>` заполняются из контекста — поэтому после ошибки форма выглядит так, как её заполнил пользователь.

## 📚 Счётчик и пустое состояние

Счётчик уже в шаблоне: `{{ comments|length }}` в `h2`. Пока комментариев нет, выводится пустое состояние из `{% empty %}` — «Пока нет комментариев — станьте первым». Когда появляется первый комментарий, оно пропадает.

## 🧪 Проверка длины — задание

В рабочей копии пока проверяется только пустота полей. По плану блока 4 нужно добавить проверку длины: **текст не короче 5 символов**, а «быстрым» — ещё и имя не короче 2. Вот как это выглядит учебным фрагментом (в рабочую копию ещё не внесено):

```python
# учебный фрагмент: проверки длины в рабочую копию ещё не внесены
        if not author_name:
            errors["author_name"] = "Укажите имя"
        elif len(author_name) < 2:
            errors["author_name"] = "Имя слишком короткое — минимум 2 символа"

        if not text:
            errors["text"] = "Напишите комментарий"
        elif len(text) < 5:
            errors["text"] = "Комментарий слишком короткий — минимум 5 символов"
```

Ошибка по-прежнему кладётся в `errors`, поэтому выводится рядом с полем и не даёт создать запись в базе.

## 🛠️ Стили формы комментария

Форма без стилей выглядела как поля из 90-х, поэтому в конец `blog.css` добавили блоки для комментариев и формы. Ключевая часть — сама форма и поля:

```css
/* blog/static/blog/css/blog.css — фрагмент: форма комментария */
.comment-form {
  display: grid;
  gap: 14px;
  padding: 20px;
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  background: var(--surface-soft);
}

.comment-form__row {
  display: grid;
  gap: 6px;
}

.comment-form input[type="text"],
.comment-form textarea {
  width: 100%;
  padding: 10px 14px;
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-sm);
  background: var(--surface);
  color: var(--text);
  font: inherit;
  transition:
    border-color 0.15s ease,
    box-shadow 0.15s ease;
}

.comment-form .error {
  margin: 0;
  color: #b42318;
  font-size: 0.86rem;
}
```

Стили используют те же переменные, что и остальной блог: `--border`, `--radius-md`, `--surface-soft`, `--accent`. `.comment-form .error` красит текст ошибки в красный, а `input:focus` подсвечивает поле акцентной рамкой. Карточка комментария — `.comment`, мета автора и даты — `.comment__meta`.

> [!tip] CSS браузер запоминает надолго
> После правки стилей браузер может показать старую копию `blog.css` из кеша — «ничего не изменилось». Помогает `Ctrl+F5` или отключённый кеш в DevTools. Надёжный приём — метка версии в ссылке: `{% static 'blog/css/blog.css' %}?v=62`.

## ⚠️ Ловушки

**`categories` внутри `if request.method == "GET":` — UnboundLocalError.** Именно так и было в первой версии: переменная создавалась только в ветке GET, а контекст брал её для всех запросов. На POST с ошибкой Django падал с `cannot access local variable 'categories' where it is not associated with a value`. Лечится переносом `categories` в общий `context`.

**Забыли `comments` в контексте.** Шаблон молча не выведет ни одного комментария, хотя в базе они есть, а счётчик покажет 0. Список `comments` обязан быть в контексте.

**Забыли `{% csrf_token %}`.** Форма не дойдёт до вью — 403 (см. [[62_csrf_protection]]).

**Отступы внутри `<textarea>`.** Отступы и переносы между тегами становятся частью текста комментария. Пишите `{{ text }}` вплотную к тегам.

> [!warning] Ошибка на POST — не повод отвечать редиректом
> При ошибке выводим форму заново через `render` с `errors`. Редирект после ошибки потеряет и сообщения, и введённый текст.

## 🔗 Что дальше

Комментарий сохраняется, но на успешный POST вью отвечает страницей — и F5 создаёт дубль. Как это лечится паттерном PRG — в [[62_prg_and_f5]], а уведомление «Комментарий добавлен!» разобрано в [[62_django_messages]]. Теория формы — [[62_html_form_theory]], защита — [[62_csrf_protection]].
