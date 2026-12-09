from .models import Post

def blog_info(request):
    # Тут можно было использовать и Post.objects.filter(status="published").count(), но лучше использовать Post.Status.PUBLISHED, чтобы не было проблем с опечатками
    total_posts = Post.objects.filter(status=Post.Status.PUBLISHED).count()
    return {
        "site_name": "Межпространственный блог",
        "published_count": total_posts,
    }

