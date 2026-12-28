---
type: lesson
status: final
created: 2026-12-28
updated: 2026-12-29
tags: [django, python, 621, forms, validation, uploads]
summary: |
  Серверная валидация загружаемой обложки в PostForm через clean_image() и
  Pillow: проверка веса файла, реального формата, размеров в пикселях,
  фильтр isinstance(image, UploadedFile) и обязательный image.seek(0).
related: ["[[64_modelform_postform]]", "[[64_post_create_and_files]]", "[[63_custom_validation_clean]]"]
---

# Валидация загружаемой обложки в `PostForm` через Pillow (`clean_image`)

## 🎯 Зачем валидировать изображения на сервере

Поле `models.ImageField` из коробки проверяет лишь то, что загруженный файл вообще является картинкой. Для реального сайта этого мало: пользователь может залить файл на 25 МБ и забить диск, загрузить крошечную иконку `50×50` (обложка растянется и превратится в «мыло») или гигантский снимок `8000×6000`, а ещё — переименовать `.gif` или `.bmp` в `.jpg`. Проверка только по расширению файла такую подмену пропустит, а **Pillow** (`PIL.Image`) читает реальный формат внутри самого файла.

> [!info] Ставить новые пакеты не нужно
> Библиотека **Pillow** уже установлена в проекте — без неё `models.ImageField` в Django вообще не работает.

## 🛠️ Готовый код в `blog/forms.py`

Добавляем импорты `Image` из Pillow и `UploadedFile` из `django.core.files.uploadedfile` в начало `blog/forms.py`.

```python
# blog/forms.py — фрагмент: импорты для валидации изображений
from PIL import Image
from django import forms
from django.core.files.uploadedfile import UploadedFile

from .models import Post
```

Внутри класса `PostForm` (рядом с `class Meta`) добавляем метод `clean_image(self)`.

```python
# blog/forms.py — фрагмент: метод clean_image() в PostForm
    def clean_image(self):
        image = self.cleaned_data.get("image")

        # Пусто, нажато «Очистить» (False) или старая обложка при редактировании
        if not image or not isinstance(image, UploadedFile):
            return image

        # 1. Вес файла (до 2 МБ)
        max_size_mb = 2
        if image.size > max_size_mb * 1024 * 1024:
            raise forms.ValidationError(
                f"Файл слишком большой (максимум {max_size_mb} МБ)."
            )

        # 2. Реальный формат и размеры в пикселях через Pillow
        with Image.open(image) as img:
            if img.format not in {"JPEG", "PNG", "WEBP"}:
                raise forms.ValidationError(
                    "Допустимые форматы обложки: JPG, PNG или WebP."
                )
            width, height = img.size

        # Важно вернуть курсор в начало файла после чтения Pillow,
        # иначе form.save() сохранит битый/пустой файл
        image.seek(0)

        if width < 400 or height < 200:
            raise forms.ValidationError(
                f"Картинка слишком маленькая ({width}×{height}). Минимум — 400×200 px."
            )
        if width > 4000 or height > 4000:
            raise forms.ValidationError(
                f"Картинка слишком большая ({width}×{height}). Максимум — 4000×4000 px."
            )

        return image
```

## ⚠️ Четыре главные ловушки при валидации файлов

1. **Редактирование поста без замены обложки (`isinstance(image, UploadedFile)`):** когда вы меняете только заголовок в `post_edit`, в `self.cleaned_data["image"]` лежит не новый загруженный файл (`UploadedFile`), а старый `ImageFieldFile` с диска. Проверка `not isinstance(image, UploadedFile)` не даёт перепроверять старый файл заново. А если нажата галочка «Очистить», в `image` приходит `False` — условие `if not image` спокойно пропускает и `None`, и `False`.
2. **Забытый `image.seek(0)`:** когда `Image.open(image)` читает байты картинки, внутренний курсор файла сдвигается вперёд. Без `image.seek(0)` последующий `form.save()` прочитает файл с середины или конца и запишет на диск пустую или битую картинку.
3. **Расширение файла против реального формата (`img.format`):** проверка `image.name.endswith(".jpg")` смотрит только на буквы после точки, а `img.format` в Pillow читает заголовок самого файла (`"JPEG"`, `"PNG"`, `"WEBP"` — *для `.jpg` формат всегда называется `"JPEG"`*).
4. **Забытый `return image` в конце:** как и в любом методе `clean_<field>()`, без `return image` в `cleaned_data["image"]` улетит `None` и картинка не сохранится.

> [!warning] Не пропускайте `image.seek(0)`
> Это самая коварная ошибка при работе с Pillow: валидация проходит без единого предупреждения, но на диске оказывается повреждённый файл, который не открывается в браузере.

## 📊 Короткая шпаргалка

| Что проверяем | Чем в коде | Порог в проекте |
|---|---|---|
| Новый ли это файл | `isinstance(image, UploadedFile)` | пропускаем `None`, `False` и старый файл |
| Вес файла (в байтах) | `image.size` | `<= 2 * 1024 * 1024` (2 МБ) |
| Реальный формат | `img.format` (Pillow) | `{"JPEG", "PNG", "WEBP"}` |
| Размеры в пикселях | `width, height = img.size` | от `400×200` до `4000×4000` |
| Сброс курсора | `image.seek(0)` | обязательно после `Image.open(image)` |

## 🧪 Как проверить в браузере

1. Попробуйте загрузить картинку тяжелее 2 МБ — под полем «Обложка» появится красная ошибка `.errorlist`, а рамка поля станет красной благодаря `.comment-form__row:has(.errorlist) input[type="file"]` в `blog.css`.
2. Попробуйте загрузить `.gif` или иконку меньше `400×200` — сработает соответствующее сообщение `ValidationError`.
3. Загрузите нормальный `.jpg` или `.webp` — пост сохранится, а картинка корректно откроется на детальной странице (это подтверждает, что `image.seek(0)` не забыт).
4. Откройте редактирование этого поста, измените заголовок без выбора нового файла и сохраните — валидация не мешает, старая обложка остаётся на месте.

> [!tip] Единый стиль ошибок
> Все ошибки `clean_image()` используют те же классы `.errorlist` и `:has(.errorlist)`, которые мы настроили на 63-м занятии в [[63_form_errors_css_has]].
