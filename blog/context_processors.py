from .models import Post
from django.core.cache import cache

def blog_info(request):
    # Тут можно было использовать и Post.objects.filter(status="published").count(), но лучше использовать Post.Status.PUBLISHED, чтобы не было проблем с опечатками
    # Метод cache.get_or_set() проверяет, есть ли в кеше ключ "published_count". Если есть, то возвращает его значение. Если нет, то вычисляет значение (в данном случае количество опубликованных постов), сохраняет его в кеше на 60 секунд и возвращает.

    published_count = cache.get_or_set(
        "published_count",
        lambda: Post.objects.filter(status=Post.Status.PUBLISHED).count(),
        timeout=60,
    )
    return {
        "site_name": "Межпространственный блог",
        "published_count": published_count,
    }

