from PIL import Image
from django import forms
from django.core.files.uploadedfile import UploadedFile

from .models import Post


class CommentForm(forms.Form):
    author_name = forms.CharField(
        label="Имя",
        min_length=2,
        max_length=80,
        widget=forms.TextInput(attrs={"placeholder": "Например: Морти"}),
    )
    text = forms.CharField(
        label="Комментарий",
        min_length=5,
        max_length=5000,
        widget=forms.Textarea(attrs={"placeholder": "Напишите комментарий", "rows": 5}),
    )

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
