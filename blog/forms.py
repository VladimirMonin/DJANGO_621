from django import forms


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
