from pydoc import text
import re

from django.core.paginator import Paginator
from django.db.models import Q, Count, F
from django.http import HttpResponse

from django.contrib import messages
from django.shortcuts import get_object_or_404, render, redirect
from django.utils import timezone

from .models import Category, Post, Comment


def index(request):
    return HttpResponse("<h1>Привет из Django 6.1!</h1>")


def post_list(request):
    # --- 1. Читаем, что пользователь прислал в адресе (GET-параметры) ---
    # q — текст из поля поиска (name="q"), strip() убирает пробелы по краям
    q = request.GET.get("q", "").strip()

    # cat — выбранная категория (name="cat"); пустая строка = «Все категории»
    cat = request.GET.get("cat", "").strip()

    # getlist() - возвращает список значений для одного и того же параметра
    # Например, ?in=title&in=text -> ["title", "text"]; чекбоксы не отмечены -> []
    search_in = request.GET.getlist("in")

    # Поля, по которым умеем искать (только эти значения приходят с чекбоксов формы)
    SEARCH_FIELDS = ("title", "description", "text")

    # Читаем 'or' буквально: если после чистки список полей пустой
    # (ни один чекбокс не отмечен -> параметра in в адресе нет -> [];
    #  либо пришло неизвестное значение вроде ?in=foo), —
    # подставляем ВСЕ три поля. То есть пустой список означает «искать везде»:
    # по заголовку ИЛИ описанию ИЛИ тексту. Если чекбоксы отмечены —
    # ищем только в них. Этот же список уходит в шаблон: на старте все три
    # чекбокса отрисованы отмеченными.
    search_in = [f for f in search_in if f in SEARCH_FIELDS] or list(SEARCH_FIELDS)

    # --- 2. Базовый QuerySet постов (с жадной загрузкой связей) ---
    # Берём только опубликованные посты, свежие сверху.
    # select_related("category") — связь ForeignKey (у поста ОДНА категория):
    #   приклеит таблицу категорий через SQL INNER JOIN прямо в этот же запрос.
    # prefetch_related("tags") — связь ManyToManyField (у поста МНОГО тегов):
    #   вытащит все теги для постов текущей страницы одним отдельным запросом WHERE post_id IN (...).
    # Итог: вместо 10 лишних запросов в цикле шаблона (5 за категориями + 5 за тегами)
    # база получает всего 1 доп. запрос на теги, а категории приезжают вообще бесплатно.
    # posts = Post.objects.filter(status="published").select_related("category").prefetch_related("tags").order_by("-id")
    posts = (
        Post.objects.filter(status="published")  # только опубликованные
        .select_related("category")  # жадно тянем категории
        .prefetch_related("tags")  # жадно тянем теги
        .order_by("-id")  # свежие сверху
    )

    # --- 3. Фильтр по категории ---
    # cat приходит из radio-кнопок; значение — название категории (category.name).
    # category__name — переход по связи ForeignKey в таблицу категорий,
    # поэтому сравниваем именно с полем name.
    if cat:
        posts = posts.filter(category__name=cat)

    # --- 4. Поиск по тексту q ---
    # Если q пустой — весь блок пропускается, фильтра по тексту нет.
    if q:
        # re.escape экранирует спецсимволы регулярки (. * + ? и т.п.),
        # чтобы пользовательский ввод не ломал шаблон поиска
        pattern = re.escape(q)

        # Поля, где реально ищем: либо отмеченные чекбоксы, либо все три
        # (подставлены через 'or' выше — тогда ищем везде).
        active_fields = search_in
        q_filter = Q()  # пустой Q; условия накапливаем ниже через |=

        # __iregex — поиск по регулярке без учёта регистра (работает и с кириллицей
        # в SQLite, в отличие от __icontains).
        # |= — логическое ИЛИ: достаточно совпадения в заголовке ИЛИ описании ИЛИ тексте.
        # Если чекбоксы не отмечены, в active_fields уже лежат все три поля.
        if "title" in active_fields:
            q_filter |= Q(title__iregex=pattern)

        if "description" in active_fields:
            q_filter |= Q(description__iregex=pattern)

        if "text" in active_fields:
            q_filter |= Q(text__iregex=pattern)

        posts = posts.filter(q_filter)

    # --- 5. Пагинация: по 5 постов на страницу ---
    # Номер страницы берём из адреса ?page=...; get_page() сам подставит
    # первую страницу при неверном номере и последнюю при выходе за границы
    page_number = request.GET.get("page", 1)
    paginator = Paginator(posts, 5)
    page_obj = paginator.get_page(page_number)

    # --- 6. Счётчики постов у категорий для формы ---
    # annotate добавляет каждой категории новое поле posts_count (в БД ничего не пишет).
    # Count("posts", filter=...) считает только опубликованные посты категории —
    # это число печатается в скобках у radio-кнопок в шаблоне.
    categories = Category.objects.annotate(
        posts_count=Count("posts", filter=Q(posts__status="published"))
    )

    # --- 7. Контекст для шаблона ---
    context = {
        # посты текущей страницы (список объектов) — для цикла в шаблоне
        "posts": page_obj.object_list,
        # объект страницы: номер, всего страниц, has_previous/has_next — для пагинации
        "page_obj": page_obj,
        # категории с посчитанным posts_count — для radio-кнопок
        "categories": categories,
        "page_title": "Межпространственный блог",
        # q и cat возвращаем в форму, чтобы поле ввода и radio не сбрасывались
        "q": q,
        "cat": cat,
        # какие чекбоксы нарисовать отмеченными (на старте — все три)
        "search_in": search_in,
    }

    # --- 8. Ответ: полная страница или только фрагмент для HTMX ---
    # request.htmx — True, если запрос пришёл от HTMX (заголовок HX-Request)
    if request.htmx:
        import time

        time.sleep(2)  # учебная имитация долгого запроса, чтобы было видно индикатор
        # "blog/post_list.html#results" рендерит ТОЛЬКО содержимое partialdef results
        # (без <html>, <head> и формы) — htmx вставит его внутрь #results
        return render(request, "blog/post_list.html#results", context)

    # Обычный GET: отдаём всю страницу целиком
    return render(request, "blog/post_list.html", context)


def post_detail(request, post_id=None, post_slug=None):

    # Проверим что передан пост id
    if post_id is not None:
        # Мы либо находим, либо возвращаем 404
        post = get_object_or_404(Post, id=post_id)

    else:
        # Значит пробуем по slug
        post = get_object_or_404(Post, slug=post_slug)

    # Обработка комментариев имя, текст и ошибки
    author_name = ""
    text = ""
    errors = {}

    if request.method == "POST":
        author_name = request.POST.get("author_name", "").strip()
        text = request.POST.get("text", "").strip()

        if not author_name:
            errors["author_name"] = "Укажите имя"
        if not text:
            errors["text"] = "Напишите комментарий"

        if not errors:
            Comment.objects.create(post=post, author_name=author_name, text=text)
            messages.success(request, "Комментарий добавлен!")
            return redirect("post_detail_by_slug", post_slug=post.slug)

    if request.method == "GET":
        # Увеличиваем счетчик просмотров через F-выражение, чтобы избежать гонки при параллельных запросах
        Post.objects.filter(pk=post.pk).update(views=F("views") + 1)

        # Обновляем объект post из базы данных, чтобы получить актуальное значение поля views
        post.refresh_from_db(fields=["views"])

    # Общий контекст на GET и POST
    context = {
        "post": post,
        "categories": Category.objects.all(),
        "page_title": post.title,
        "author_name": author_name,
        "text": text,
        "errors": errors,
        "comments": post.comments.all().order_by("-created_at"),  # последние сверху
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
    post = get_object_or_404(Post, slug=post_slug)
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


def comment_edit(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    errors = {}

    if request.method == "GET":
        author_name = comment.author_name
        text = comment.text

    elif request.method == "POST":
        # При Post запросе мы ОБНОВЛЯЕМ данные в БД присланным из браузера
        author_name = request.POST.get("author_name", "").strip()
        text = request.POST.get("text", "").strip()

        # Если данных не хватает
        if not author_name:
            errors["author_name"] = "Укажите имя"
        if not text:
            errors["text"] = "Напишите комментарий"

        if not errors:
            # Обновляем поля объекта comment и сохраняем его в БД
            comment.author_name = author_name
            comment.text = text
            comment.save()

            messages.success(request, "Комментарий обновлён!")
            return redirect("post_detail_by_slug", post_slug=comment.post.slug)

    context = {
        "comment": comment,
        "page_title": f"Редактирование комментария #{comment.id}",
        "author_name": author_name,
        "text": text,
        "errors": errors,
    }
    return render(request, "blog/comment_edit.html", context)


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
