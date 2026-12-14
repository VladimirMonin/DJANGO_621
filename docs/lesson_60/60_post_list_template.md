---
type: lesson
status: final
created: 2026-12-14
updated: 2026-12-14
tags: [django, python, 621, templates, htmx]
summary: |
  Разбор post_list.html: форма с method="get" и hx-атрибутами, сохранение q/cat/in,
  radio категорий со счётчиками, чекбоксы «где искать» по умолчанию, partialdef
  #results и пагинация через querystring.
related: ["[[60_post_list_view]]"]
---

# Шаблон `post_list.html`: форма, `#results` и два пути запроса

Шаблон списка публикаций решает две задачи: рисует форму с сохранёнными значениями и выводит выдачу внутри блока `#results`. Одна и та же разметка работает и при обычной загрузке страницы, и при HTMX-обмене: вью возвращает либо весь документ, либо только начинку `#results`, а шаблон не знает, какой путь выбран.

Вся форма при этом живёт **снаружи** `#results` и при HTMX-обновлении не перерисовывается — именно поэтому введённый текст и отмеченные галочки остаются на месте. Ниже разбираем форму по атрибутам, категории и чекбоксы, а затем блок выдачи и пагинацию. Общая схема обмена с вью — в заметке [[60_post_list_view]].

## 📚 Форма: обычный GET и HTMX на одних данных

Форма отправляется методом `get` на маршрут `post_list`: при нажатии «Найти» или Enter браузер собирает параметры в адрес и загружает страницу заново. Те же поля работают и для HTMX — атрибуты `hx-get`, `hx-trigger`, `hx-target`, `hx-swap` вешают на ту же форму фоновые запросы. В `hx-trigger` перечислены три события: ввод в поле поиска с задержкой 1000 мс (`keyup changed delay:1000ms from:#search`), переключение категории и изменение любого чекбокса `in`.

```html
<!-- blog/templates/blog/post_list.html -->
<form class="search-form"
      method="get"
      action="{% url 'post_list' %}"
      hx-get="{% url 'post_list' %}"
      hx-trigger="keyup changed delay:1000ms from:#search, change from:input[name='cat'], change from:input[name='in']"
      hx-target="#results"
      hx-swap="innerHTML"
      hx-indicator="#results">
```

`hx-target="#results"` и `hx-swap="innerHTML"` означают: ответ вставляется внутрь блока `#results`, заменяя его содержимое. `hx-indicator="#results"` на время запроса добавляет блоку класс `htmx-request`, по которому CSS показывает состояние загрузки. Поле поиска сохраняет введённый текст через `value="{{ q }}"`, а параметра `page` в форме нет — значит новый поиск автоматически сбрасывает выдачу на первую страницу.

```html
<!-- blog/templates/blog/post_list.html -->
<label for="search">Поиск по публикациям</label>
<input id="search" type="search" name="q" value="{{ q }}">
```

> [!note] «Найти» и Enter — это обычный GET
> HTMX слушает только перечисленные в `hx-trigger` события — `keyup` и `change`. Кнопка `submit` и Enter отправляют форму нативно: браузер сам добавляет параметры в адрес и перезагружает страницу целиком. Поэтому оба пути выдачи выглядят одинаково, но один идёт через HTMX, а другой — обычной навигацией.

## 📚 Категории и чекбоксы: что отмечено на старте

Radio-кнопки категорий строятся циклом по `categories`. У варианта «Все категории» пустое значение `value=""` — оно превращается в пустой `cat` и отключает фильтр по категории. У остальных `value` равен имени категории, поэтому вью и фильтрует по `category__name=cat`. Отметка `checked` ставится по совпадению с `cat`, а число в скобках — это `category.posts_count` из `annotate` во вью.

```html
<!-- blog/templates/blog/post_list.html -->
<input type="radio" name="cat" value="" {% if not cat %}checked{% endif %}> Все категории
{% for category in categories %}
    <label>
        <input type="radio"
               name="cat"
               value="{{ category.name }}"
               {% if cat == category.name %}checked{% endif %}>
        {{ category.name }} ({{ category.posts_count }})
    </label>
{% endfor %}
```

Чекбоксы «Где искать» называются одинаково — `name="in"`, — но имеют разные значения: `title`, `description`, `text`. Отмечены они, когда значение входит в `search_in`. Во вью этот список нормализуется: если ни один чекбокс не отмечен, приходит пустой список и вью подставляет все три поля, поэтому на первом открытии страницы все галочки стоят.

```html
<!-- blog/templates/blog/post_list.html -->
<input type="checkbox" name="in" value="title"
       {% if "title" in search_in %}checked{% endif %}> В заголовке
<input type="checkbox" name="in" value="description"
       {% if "description" in search_in %}checked{% endif %}> В описании
<input type="checkbox" name="in" value="text"
       {% if "text" in search_in %}checked{% endif %}> В тексте
```

| Что выбрано в форме | Адрес | `search_in` во вью | Где ищем |
|---|---|---|---|
| ничего не отмечено | `?q=дом` | все три поля | заголовок ИЛИ описание ИЛИ текст |
| только «В заголовке» | `?q=дом&in=title` | `["title"]` | только заголовок |
| «В заголовке» и «В тексте» | `?q=дом&in=title&in=text` | `["title", "text"]` | заголовок ИЛИ текст |
| все три галочки | три параметра `in` | все три поля | везде |

> [!warning] Снял все галочки — ищем везде
> Браузер не отправляет неотмеченные чекбоксы, поэтому параметра `in` в адресе нет. Вью через `or` подставляет все три поля, и поиск снова идёт везде. После полной перезагрузки страницы все три галочки снова окажутся отмеченными — это честное отражение правила «ничего не отмечено = все поля».

## 🧩 `#results` и `partialdef results inline`

Выдача лежит в `<section id="results">`, а внутри неё объявлен именованный фрагмент `{% partialdef results inline %}`. При обычной загрузке фрагмент просто рендерится на своём месте; при HTMX-запросе вью возвращает `"blog/post_list.html#results"` и Django отдаёт только содержимое этого фрагмента. Поэтому `<section id="results">` находится **снаружи** partialdef: при замене `innerHTML` в блок попадает только начинка, а не второй такой же section.

```html
<!-- blog/templates/blog/post_list.html -->
<section id="results" class="post-list">
    {% partialdef results inline %}
        {% for post in posts %}
            {% include "blog/post_card_include.html" %}
        {% empty %}
            <p class="empty-state">Публикаций по вашему запросу не найдено.</p>
        {% endfor %}
```

Цикл перебирает `posts` — список объектов текущей страницы из контекста. `include` вставляет карточку `post_card_include.html` и получает текущий `post` как переменную цикла. Ветка `{% empty %}` срабатывает, когда список пуст, и показывает сообщение вместо карточек.

> [!tip] Форма остаётся в DOM
> При HTMX-обмене меняется только содержимое `#results`, а форма с полями — нет. Поэтому введённый текст и отмеченные чекбоксы не мигают и не требуют повторного заполнения. Это главное отличие от полной перезагрузки, при которой значения восстанавливаются из контекста `q`, `cat`, `search_in`.

## 📚 Пагинация и `{% querystring %}`

Пагинация выводится, только если страниц больше одной. Ссылки «Назад» и «Вперёд» собираются тегом `{% querystring page=... %}`: он берёт текущие GET-параметры и меняет только `page`, сохраняя `q`, `cat` и все отмеченные `in`. У каждой ссылки два адреса: `href` — для обычного перехода, `hx-get` — для фонового обновления того же `#results`.

```html
<!-- blog/templates/blog/post_list.html -->
{% if page_obj.has_previous %}
    <a class="pagination__link"
       href="{% querystring page=page_obj.previous_page_number %}"
       hx-get="{% querystring page=page_obj.previous_page_number %}"
       hx-target="#results"
       hx-swap="innerHTML">← Назад</a>
{% endif %}
<span class="pagination__current">{{ page_obj.number }} / {{ page_obj.paginator.num_pages }}</span>
{% if page_obj.has_next %}
    <a class="pagination__link"
       href="{% querystring page=page_obj.next_page_number %}"
       hx-get="{% querystring page=page_obj.next_page_number %}"
       hx-target="#results"
       hx-swap="innerHTML">Вперёд →</a>
{% endif %}
```

Если бы ссылка несла только `page=2`, вью на новом запросе прочитала бы пустые `q` и `cat` и показала бы все посты. `{% querystring %}` сохраняет фильтры автоматически. Счётчик `page_obj.number / page_obj.paginator.num_pages` показывает текущую страницу и общее число страниц, а `has_previous` и `has_next` прячут ненужные стрелки на краях.

## ⚠️ Ловушки шаблона

**Section внутри partialdef.** Если завернуть `<section id="results">` внутрь `{% partialdef results inline %}`, при HTMX-обмене в `#results` вставится ещё один `<section id="results">` — вложенный блок и сломанная разметка. Поэтому partialdef оборачивает только начинку.

**checked по `search_in`.** Условие `{% if "title" in search_in %}` работает, потому что вью всегда передаёт список из трёх полей (при пустом вводе — все три). Если однажды убрать нормализацию во вью, на старте чекбоксы окажутся снятыми, хотя поиск всё равно будет идти по всем полям.

**«Сбросить» — обычная ссылка.** Она ведёт на `/posts/` без параметров и перезагружает страницу целиком: очищаются `q`, `cat` и `in`, пагинация возвращается на первую страницу, галочки снова все отмечены.

## 🔗 Что дальше

Как вью читает параметры, собирает `Q`-поиск, считает категории и выбирает между полной страницей и фрагментом — в заметке [[60_post_list_view]]. Общая схема обмена — `docs/images/60_diagram_template_view.svg`, исходник — `docs/Диаграммы/lesson_60_03_template_view.excalidraw`.
