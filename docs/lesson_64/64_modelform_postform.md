---
type: lesson
status: final
created: 2026-12-28
updated: 2026-12-29
tags: [django, python, 621, forms, models, css]
summary: |
  Форма PostForm на базе forms.ModelForm: отличия от forms.Form, правило
  безопасности с явным fields и оформление ManyToMany-тегов как пилюль через
  CheckboxSelectMultiple и CSS.
related: ["[[64_comment_edit_initial]]", "[[64_post_create_and_files]]", "[[64_post_edit_instance]]", "[[64_image_validation_pillow]]"]
---

# `PostForm(forms.ModelForm)`, безопасность `fields` и виджет тегов

## 🎯 Чем `ModelForm` отличается от `forms.Form`

В обычном `forms.Form` мы описываем каждое поле заново. В `forms.ModelForm` мы указываем модель внутри `class Meta`, и Django сам строит форму на основе `blog/models.py`: подтягивает типы и `verbose_name`, делает выпадающий список для `choices` (`status`), выбор объекта для `ForeignKey` (`category`), множественный выбор для `ManyToManyField` (`tags`), загрузку файла для `ImageField` (`image`) и сам проверяет уникальность `slug` на уровне валидации формы (вместо падения БД с `IntegrityError`).

На инфографике ниже собраны ключевые отличия обоих подходов и главное правило безопасности для `ModelForm`.

![Сравнение forms.Form и forms.ModelForm и правило безопасности с явным fields](../images/64_diagram_form_vs_modelform.webp)

Итог простой: `ModelForm` убирает дублирование между `models.py` и `forms.py` и берёт сохранение объекта, обложки и связей на себя.

## 🛠️ Код `PostForm` в `blog/forms.py`

Ниже приведено объявление класса `PostForm` из `blog/forms.py` (метод `clean_image()` подробно разобран в отдельной заметке [[64_image_validation_pillow]]).

```python
# blog/forms.py — фрагмент: объявление PostForm и class Meta
class PostForm(forms.ModelForm):
    class Meta:
        model = Post

        # fields = "__all__"
        # __all__ это ВСЕ. Но рейтинг, просомтры, дата создания лучше не давать пользователю. Поэтому лучше перечислить поля, которые мы хотим видеть в форме.
        fields = (
            "title",
            "slug",
            "author",
            "category",
            "description",
            "text",
            "tags",
            "image",
            "status",
        )
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "text": forms.Textarea(attrs={"rows": 6}),
            "tags": forms.CheckboxSelectMultiple(),
        }
```

## ⚠️ Правило безопасности: всегда явный `fields`

Никогда не оставляйте `fields = "__all__"` на рабочих формах. В модели `Post` есть служебные поля (`views`, `created_at`, `updated_at`, `rating`), которые пользователь не должен редактировать напрямую. Кроме того, если позже в модель добавится новое служебное поле (например, флаг модерации), при `"__all__"` оно автоматически появится в форме для всех пользователей.

> [!warning] Не используйте `fields = "__all__"`
> Явный кортеж `fields = (...)` работает как белый список: в форму попадает только то, что вы сами разрешили отправлять с клиента.

## 🛠️ Удобный выбор тегов: `CheckboxSelectMultiple` и CSS

По умолчанию Django рисует `ManyToManyField` как стандартный `<select multiple>`, где теги приходится выбирать с зажатым `Ctrl`. Замена виджета на `forms.CheckboxSelectMultiple()` превращает теги в удобный набор чекбоксов внутри `<div id="id_tags">`, а правила в `blog/static/blog/css/blog.css` оформляют их в кликабельные пилюли (в стиле фильтров `.search-cats`).

```css
/* blog/static/blog/css/blog.css — фрагмент: чекбоксы тегов как пилюли */
#id_tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

#id_tags label {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border: 1px solid var(--border);
  border-radius: var(--radius-pill);
  background: var(--surface);
  font-size: 0.9rem;
  font-weight: 500;
  cursor: pointer;
  transition:
    border-color 0.15s ease,
    background 0.15s ease,
    color 0.15s ease;
}

#id_tags label:hover {
  border-color: var(--accent);
  background: var(--accent-soft);
}

#id_tags label:has(input:checked) {
  border-color: var(--accent);
  background: var(--accent-soft);
  color: var(--accent-hover);
  font-weight: 600;
}

#id_tags input[type="checkbox"] {
  accent-color: var(--accent);
  margin: 0;
}
```

> [!tip] Не видно новых стилей?
> Если после правки `blog.css` браузер показывает старое оформление, сделайте жёсткое обновление кэша **`Ctrl + Shift + R`**: в Firefox обычный `F5` часто держит старую копию CSS.
