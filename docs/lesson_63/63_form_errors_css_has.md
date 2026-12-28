---
type: lesson
status: final
created: 2026-12-23
updated: 2026-12-29
tags: [django, python, 621, forms, css]
summary: |
  Стилизация встроенных списков ошибок Django (.errorlist и .errorlist.nonfield)
  в blog.css и подсветка проблемных полей через современный CSS-селектор :has().
related: ["[[63_form_rendering_and_novalidate]]", "[[63_custom_validation_clean]]", "[[64_modelform_postform]]"]
---

# Стилизация ошибок Django-форм и CSS-селектор `:has()`

## 📚 Какие HTML-классы создаёт сам Django

Когда в шаблоне выводится `{{ field.errors }}` или `{{ form.non_field_errors }}`, Django автоматически генерирует HTML-список `<ul>` с готовыми классами:

- `ul.errorlist` — ошибки конкретного поля;
- `ul.errorlist.nonfield` — общие ошибки всей формы (из метода `clean()`).

Благодаря этому мы можем красиво оформить плашки ошибок прямо в `blog/static/blog/css/blog.css`, не меняя Python-код формы и не добавляя лишних условий в шаблон.

## 🛠️ Стилизация плашек ошибок в `blog.css`

В коммите `5c4f3c2` мы убрали стандартные маркеры списка у `.errorlist`, оформили сообщения как аккуратные красные плашки с иконкой «!» через `::before` и немного усилили акцент для общих ошибок `.errorlist.nonfield`.

```css
/* blog/static/blog/css/blog.css — плашки ошибок Django-форм */
.comment-form .error {
  margin: 0;
}

.comment-form .errorlist {
  display: grid;
  gap: 6px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.comment-form .errorlist li {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 8px 12px;
  border: 1px solid #f3c4bf;
  border-left: 3px solid #d92d20;
  border-radius: var(--radius-sm);
  background: #fef3f2;
  color: #b42318;
  font-size: 0.88rem;
  font-weight: 500;
  line-height: 1.4;
}

.comment-form .errorlist li::before {
  content: "!";
  flex: 0 0 auto;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 18px;
  height: 18px;
  margin-top: 1px;
  border-radius: 50%;
  background: #d92d20;
  color: #ffffff;
  font-size: 0.75rem;
  font-weight: 700;
}

/* Общие ошибки формы из clean() (non_field_errors) — чуть заметнее */
.comment-form .errorlist.nonfield li {
  padding: 10px 14px;
  background: #fdecea;
  font-weight: 600;
}
```

> [!info] Почему у `.comment-form .errorlist.nonfield li` усилен стиль
> Ошибка поля стоит прямо под нужным `<input>` или `<textarea>`, а общая ошибка из `clean()` относится ко всей форме сразу. Более крупный отступ, плотный фон `#fdecea` и жирный шрифт помогают сразу её заметить.

## 🛠️ Подсветка проблемного поля через `:has()`

Раньше, чтобы покрасить рамку `<input>` в красный при ошибке, приходилось вручную дописывать CSS-класс через Python-код формы или условные ветки в шаблоне. Современный псевдокласс `:has()` решает эту задачу чистым CSS: он выбирает **родительский контейнер** `.comment-form__row`, если внутри него появился элемент `.errorlist`, а от него стилизует поле ввода.

```css
/* blog/static/blog/css/blog.css — красная рамка у поля с ошибкой */
.comment-form__row:has(.errorlist) input[type="text"],
.comment-form__row:has(.errorlist) textarea {
  border-color: #d92d20;
  background: #fffafa;
}

.comment-form__row:has(.errorlist) input[type="text"]:focus,
.comment-form__row:has(.errorlist) textarea:focus {
  border-color: #d92d20;
  box-shadow: 0 0 0 3px rgba(217, 45, 32, 0.15);
}
```

На занятии №64 (в коммите `afb78cb`) к этому же принципу добавилась подсветка ошибок для `select` и `input[type="file"]` — отдельным блоком в конце `blog.css`.

```css
/* blog/static/blog/css/blog.css — подсветка ошибок у select и file (урок 64) */
.comment-form__row:has(.errorlist) select,
.comment-form__row:has(.errorlist) input[type="file"] {
  border-color: #d92d20;
  background: #fffafa;
}
```

*Как это читается по-русски:* «найди строку `.comment-form__row`, внутри которой есть `.errorlist`, и покрась лежащий в ней `input`, `textarea` или `select` в красный».

> [!tip] Коротко запомнить
> Django сам добавляет классы `.errorlist` и `.errorlist.nonfield`, а родительский селектор `:has(.errorlist)` подсвечивает ошибочное поле без единой лишней строки в Python и шаблонах.
