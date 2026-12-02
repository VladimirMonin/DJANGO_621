from django.http import Http404
from django.utils import timezone
from django.shortcuts import render
from django.http import HttpResponse
from django.core.paginator import Paginator
from .models import Post, Category
from django.shortcuts import get_object_or_404

def index(request):
    return HttpResponse("<h1>Привет из Django 6.1!</h1>")


def post_list(request):
    q = request.GET.get("q", "")
    cat = request.GET.get("cat", "").strip() # Наука без страховки
    # posts = [post for post in POSTS if post["is_published"]]
    posts = Post.objects.order_by("-id")

    if cat:
        posts = posts.filter(category__name=cat)

    if q:
        # __icontains - поиск без учета регистра НЕ РАБОТАЕТ НА SQLITE
        # __contains - поиск с учетом регистра
        # __iregex - поиск по регулярному выражению без учета регистра
        # re.escape(q) - экранирует спецсимволы в поисковом запросе, чтобы не ломать регулярку
        import re
        posts = posts.filter(title__iregex=re.escape(q))

    # Получаем номер страницы из GET-параметров
    page_number = request.GET.get("page", 1)

    # Пагинация постов по 5 шт. на страницу
    paginator = Paginator(posts, 5)

    # Получаем объект страницы с постами
    page_obj = paginator.get_page(page_number)

    context = {
        "posts": page_obj.object_list,
        "page_obj": page_obj,
        "categories": Category.objects.all(),
        "page_title": "Межпространственный блог",
        "q": q,
        "cat": cat,
    }
    if request.htmx:
        import time

        time.sleep(2)  # имитация долгой работы сервера
        return render(request, "blog/post_list.html#results", context)
    return render(request, "blog/post_list.html", context)


def post_detail(request, post_id=None, post_slug=None):

    # Проверим что передан пост id
    if post_id is not None:
        # Мы либо находим, либо возвращаем 404
        post = get_object_or_404(Post, id=post_id)

    else:
        # Значит пробуем по slug
        post = get_object_or_404(Post, slug=post_slug)


    categories = Category.objects.all()

    context = {
        "post": post,
        "categories": categories,
        "page_title": post.title,
    }
    return render(request, "blog/post_detail.html", context)


def clock_view(request):
    return render(request, "blog/clock.html", {"now": timezone.localtime()})


def clock_fragment(request):
    import time

    # time.sleep(2)
    return render(request, "blog/clock.html#clock", {"now": timezone.localtime()})


def post_card_fragment(request, post_slug):
    import time

    time.sleep(2)  # имитация долгой работы сервера

    # Делаем нормальный запрос в БД через SLUG (потому что шаблон HTMX шлет SLUG)
    #TODO Что будет если пост удалили? Что будет если его сняли с публикации?
    post = Post.objects.filter(slug=post_slug).first()
    context = {"post": post}
    return render(request, "blog/post_card_include.html", context)


def search_experiment(request):
    query_method = request.method
    query_dict = request.GET
    query_path = request.path

    # Параметр q - поисковый запрос
    query = query_dict.get("q", "")
    kompot = query_dict.get("kompot", "нет компота")

    context = {
        "query_method": query_method,
        "query_dict": query_dict,
        "query_path": query_path,
        "q_value": query,
        "kompot_value": kompot,
    }

    return render(request, "blog/search_experiment.html", context)


# --- Эксперимент для занятия о фильтрах и тегах шаблонов --------------------
# Словарь LAB намеренно не связан с базой и с data.py: страница /lab/filters/
# показывает только шаблонный язык. Значения подобраны так, чтобы каждый фильтр
# светился по-разному: пустая строка против None, один против пяти, три строки
# против одной.

from datetime import datetime

LAB = {
    "title": "Дом 12, масло & мёд и ещё пара лишних слов",
    "subtitle": "",  # пустая строка: default сработает, default_if_none — нет
    "annotation": None,  # именно None: сработают оба фильтра
    "views_one": 1,  # «1 просмотр» — единственная форма
    "views_many": 5,  # «5 просмотров» — форма многих
    "views_21": 21,  # «21 просмотр» — ловушка: 21 ведёт себя как 1
    "tags": ["django", "шаблоны", "python"],
    "body": "Первая строка.\nВторая.\n\nПосле пустой.",
    "is_published": True,
    "is_draft": False,
    "published_at": datetime(2026, 11, 18, 19, 0),
    "search": "дом 12 & масло",
    "counter": 7,
    "rating_empty": "",
    "posts_mini": [
        {"name": "Альфа", "rating": 3},
        {"name": "Бета", "rating": 5},
        {"name": "Гамма", "rating": 1},
        {"name": "Дельта", "rating": None},
        {"name": "Эпсилон", "rating": "Чебурек"},
    ],
}


def lab_filters(request):
    return render(request, "blog/lab_filters.html", {"lab": LAB})
