from .models import Post

def blog_info(request):
    # TODO Пока у Post нет поля is_published, поэтому считаем по ВСЕМ
    total_posts = Post.objects.count()
    return {
        "site_name": "Межпространственный блог",
        "published_count": total_posts,
    }