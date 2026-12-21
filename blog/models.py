from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class Category(models.Model):
    """
    Категория публикации. Один ко многим с публикациями.
    """

    name = models.CharField(verbose_name="Название", max_length=100)
    slug = models.SlugField(verbose_name="Слаг", unique=True)
    description = models.TextField(verbose_name="Описание", blank=True)
    # posts - это обратная связь, по которой я могу получить ВСЕ ПОСТЫ этой категории Она указывается при объявлении ForeignKey в модели Post (related_name="posts")

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
        ordering = ["id"]

    def __str__(self):
        return self.name


class Tag(models.Model):
    """
    Теги публикации. M2M с публикациями.
    """

    name = models.CharField(verbose_name="Название", max_length=50)
    slug = models.SlugField(verbose_name="Слаг", unique=True, allow_unicode=True)
    # related_name="posts", мы сможем взять тег, и сказать tag.posts.all()

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Тег"
        verbose_name_plural = "Теги"
        ordering = ["name"]


class Post(models.Model):
    """
    Публикация. Один ко многим с категориями.
    """

    class Status(models.TextChoices):
        DRAFT = "draft", "Черновик"
        PUBLISHED = "published", "Опубликован"

    title = models.CharField(verbose_name="Заголовок", max_length=200)
    text = models.TextField(verbose_name="Текст")
    # ОДИН КО МНОГИМ живет со стороны ОДНОГО (тут мы можем сказать что у поста только ОДНА категория))
    category = models.ForeignKey(
        Category,
        verbose_name="Категория",
        on_delete=models.PROTECT,
        related_name="posts",
    )
    slug = models.SlugField(verbose_name="Слаг", unique=True)
    tags = models.ManyToManyField(
        Tag, verbose_name="Teги", related_name="posts", blank=True
    )

    status = models.CharField(
        verbose_name="Статус",
        max_length=10,
        choices=Status.choices,
        default=Status.DRAFT,
    )

    views = models.PositiveBigIntegerField(verbose_name="Просмотры", default=0)

    rating = models.PositiveSmallIntegerField(
        verbose_name="Рейтинг",
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )

    description = models.TextField(
        verbose_name="Краткое описание", blank=True, default=""
    )
    author = models.CharField(
        verbose_name="Автор", max_length=100, blank=True, default=""
    )

    image = models.ImageField(
        verbose_name="Обложка",
        upload_to="posts/",
        blank=True,
        null=True,
    )

    created_at = models.DateTimeField(verbose_name="Дата создания", auto_now_add=True)
    updated_at = models.DateTimeField(verbose_name="Дата обновления", auto_now=True)

    class Meta:
        verbose_name = "Публикация"
        verbose_name_plural = "Публикации"
        ordering = ["id"]

    def __str__(self):
        return self.title



class Comment(models.Model):
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name="comments",
        verbose_name="Пост",
    )
    author_name = models.CharField(verbose_name="Имя", max_length=80)
    text = models.TextField(verbose_name="Комментарий")
    created_at = models.DateTimeField(verbose_name="Создан", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Комментарий"
        verbose_name_plural = "Комментарии"

    def __str__(self):
        return f"{self.author_name}: {self.text[:30]}"


"""
Что такое CHOICES в Django?

Способ сделать поле с ограниченным выбором значений.

Классика. Список кортежей в начале класса
STATUS_CHOICES = [
    ("draft", "Черновик"),
    ("published", "Опубликовано"),
]
status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="draft")

Второй вариант появился в Django 5.0 'это СЛОВАРЬ
STATUS_CHOICES = {
    "draft": "Черновик",
    "published": "Опубликовано",
}
status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="draft")

class Status(models.TextChoices):
    DRAFT = "draft", "Черновик"
    PUBLISHED = "published", "Опубликовано"

status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)

СУЩЕСТВУЕТ ТАК ЖЕ IntegerChoices
числа
"""


"""
Создадим несколько категорий

Category.objects.create(name="Наука", slug="science")
Category.objects.create(name="Приключения", slug="adventures")
Category.objects.create(name="Семейные катастрофы", slug="family-disasters")

categories = Category.objects.all()
categories - получаю служебный QuerySet
categories[0] - получаю объект Category
categories[0].name - получаю название категории


# Добыть категорию с id=1
cat_1 = Category.objects.get(id=1) # Тут можно использовать pk=1
cat_1 - получаю экземпляр класса Category с данными из БД
cat_1.name - получаю название категории с id=1

# Обновить категорию с id=1
cat_1.name = "Увлекательная наука"
cat_1.save()
==============


Попробую создать пост с текстом и тайтлом без категории ОШИБКА
Post.objects.create(title="Пост 1", text="Текст поста 1")

# Категория по слагу adventures
cat_adventures = Category.objects.get(slug="adventures")

# Создать пост с категорией adventures
Post.objects.create(title="Пост 1", text="Текст поста 1", category=cat_adventures)

# Создаем пост 2
post_2 = Post.objects.create(title="Пост 2", text="Текст поста 2", category=cat_adventures)

проверим
post_2

post_2.category.name

posts_adv = cat_adventures.posts.all() - получаем все посты с категорией adventures



Post - модель (чертёж таблицы) - знает поля и связи, сама строки не трогает

post - объект (экземпляр) - одна строка из БД
- post.title, post.category.name - поля одной строки
- save() - сохраняет одну запись (создает новую или обновляет существующую)
- delete() - удаляет одну запись
- пока нет save() - база ничего не знает об изменениях


Post.objects - менеджер объектов: точка входа для операций над всей таблицей
Методы которые вернут объект Post
- get() - возвращает один объект Post; 0 строк - ошибка DoesNotExist, 2 и больше - MultipleObjectsReturned
- create() - создает новый объект Post и сразу сохраняет его в БД

Методы которые вернут кортеж (объект, флаг)
- get_or_create() - нашел по условиям или создал: (obj, True) - создал, (obj, False) - нашел
- update_or_create() - нашел и перезаписал поля из defaults или создал

Методы которые вернут QuerySet (набор-запрос: 0, 1 или много строк)
- all() - возвращает все записи
- filter(...) - записи которые подходят под фильтр (точное совпадение)
- exclude(...) - записи которые не подходят под фильтр
- order_by(...) - записи по полю, "-поле" - по убыванию
- values() - набор словарей, а не объектов Post
- values_list() - набор кортежей, а не объектов Post
- distinct() - записи без повторов
- annotate() - записи с добавленными значениями
- QuerySet склеивается в цепочки: filter(...).exclude(...).order_by("-id")
- он ленивый - запрос уходит в базу когда нужен результат (print, len, цикл)

Методы которые вернут объект Post или None
- first() - первый объект набора
- last() - последний объект набора

Методы которые вернут число
- count() - сколько записей
- update(...) - сколько записей изменили (массовый UPDATE)

Методы которые вернут True/False
- exists() - есть ли хоть одна запись

Методы которые вернут кортеж (всего, {модель: сколько})
- delete() - массовое удаление записей

Остальные
- bulk_create([...]) - список созданных объектов одной вставкой
- aggregate() - словарь с агрегатным значением

ЗАПРОСЫ УРОКА 55

python manage.py shell_plus --print-sql

1. .get Добыча по ключу Даст 1 Пост (не сет) или упадет если ИХ НЕТ или ИХ НЕСКОЛЬКО
post_1 = Post.objects.get(id=1)
post_1.category.name

post_666 = Post.objects.get(id=666) # blog.models.Post.DoesNotExist
post_2 = Post.objects.get(pk=2) # pk - primary key, т.е. id

2. create Создание нового поста - возвращает объект Post
category_adventures = Category.objects.get(slug="adventures")
new_post = Post.objects.create(title="Пост 3", text="Текст поста 3", category=category_adventures)

3. first и last дадут объект Post или None (первый или последний в наборе)
first_post = Post.objects.first()
last_post = Post.objects.last()
first_post
last_post

4. Проверка существования записи 
Post.objects.exists() - есть ли хоть одна запись в таблице Post
Post.objects.filter(id=1).exists() - есть ли запись с id=1
Post.objects.filter(title="чебурек").exists() - есть ли запись с title="чебурек"

5. Count - сколько записей в таблице Post
Post.objects.count() - сколько всего постов
Post.objects.filter(title="Пост 1").count() - сколько постов с title="Пост 1"

================= Методы которые дает queryset (набор-запрос) =================

5. all() - вернет все записи в виде QuerySet (набор-запрос)
all_posts = Post.objects.all()
all_posts - ВОТ ТУТ уже будет запрос в БД

6. filter(...) - вернет записи которые подходят под фильтр (точное совпадение)
filtered_posts = Post.objects.filter(title="Пост 1")
filtered_posts - ВОТ ТУТ уже будет запрос в БД

7. Получить все посты. Отфильтровать. Обратиться к переменной (тут будет уже запрос в БД)
all_posts = Post.objects.all()
filtered_posts = all_posts.filter(title="Пост 1")
filtered_posts - ВОТ ТУТ уже будет запрос в БД

8. Сортируем посты по убыванию title
sorted_posts = Post.objects.order_by("-id")
sorted_posts - ВОТ ТУТ уже будет запрос в БД

9. Можно ли все вместе?
some_posts = Post.objects.all().filter(title="Пост 1").order_by("-id")

some_posts[0].category.name

10. Добыча постов по названию категории category__name
posts_with_category_name = Post.objects.filter(category__name="Приключения")

11. Exclude - исключить записи которые подходят под фильтр (точное совпадение)
posts_without_category_name = Post.objects.exclude(category__name="Приключения")

# Lesson 57 Работа с M2M (Many to Many) связью

Запускаем shell_plus SQL флаг 
python manage.py shell_plus --print-sql

1. Добываем категорию (пост требует указывать категорию)
all_categories = Category.objects.all()

2. можем вывести на экран все категории
all_categories

3. Выбрал с терминала Полевые приключения - добываем ее по названию
category_field_adventures = Category.objects.get(name="Полевые приключения")

4. Создаем теги
tag_3 = Tag.objects.create(name="Тег 3", slug="tag-3")
tag_4 = Tag.objects.create(name="Тег 4", slug="tag-4")

5. Создаем пост с категорией и тегами
post_3 = Post.objects.create(title="Пост 3", text="Текст поста 3", category=category_field_adventures)

6. Подвешиваем теги к посту
post_3.tags.add(tag_3, tag_4)

7. Получаем все теги поста
post_3.tags.all()

8. Удалить один из тегов
post_3.tags.remove(tag_3)

9. Очистить все теги поста
post_3.tags.clear()

10. Получить все теги поста
post_3.tags.all()

11. Получить все посты с тегом id 1
tag_1 = Tag.objects.get(id=1)
tag_1.posts.all() # related_name="posts" в модели Post


12. Как получить все посты с тегом 1 через класс поста 
tag_1_posts = Post.objects.filter(tags=tag_1)

13. Как получить все посты с тегом 1 через класс поста и фильтр по названию
tag_1_posts = Post.objects.filter(tags__name="приключения")

14. Можно совместить tags__name и __icontains
tag_1_posts = Post.objects.filter(tags__name__icontains="приключен")


Lesson 58 - проверка валидации
запускаем shell_plus
python manage.py shell_plus

post_1 = Post.objects.get(id=1)
post_1.rating = 999
post_1.save()

post_1 = Post.objects.get(id=1)
post_1.rating

post_1.full_clean() # проверка валидации полей модели

ВАЖНО! ДЖАНГО НЕ ПРОВЕРЯЕТ ВАЛИДАЦИЮ ПРИ СОХРАНЕНИИ save() - она проверяется только при работе с формами

НО МЫ МОЖЕМ ЯВНО ЭТО ВЫЗВАТЬ ЧЕРЕЗ 
метод full_clean() - проверяет все поля модели на валидность

ПРАВДА ЕГО СТОИЛО ВЫЗЫВАТЬ ДО save() - иначе мы уже сохранили в БД невалидные данные

django.core.exceptions.ValidationError: {'rating': ['Убедитесь, что это значение меньше либо равно 5.']}
>>> 


----------------------
LESSON 59

-- Подготовка
uv run python manage.py shell_plus --print-sql
from datetime import date

-- Посчитаем (как в контекстном менеджере)

Post.objects.count() - сколько всего постов
Post.objects.filter(status="published").count() - сколько опубликованных постов
Post.objects.filter(status=Post.Status.DRAFT).count() - сколько черновиков
Post.objects.filter(status="draft").count() - сколько черновиков


-- JOIN и работа с связями через лукапы

-- Имя категории конкретного поста
post_1 = Post.objects.get(id=1)
post_1.category
post_1.category.name

=================

-- Допустим нам надо отфильтровать все посты с определенной категорией Наука без страховки
filtered_1 = Post.objects.filter(category__name="Наука без страховки")
filtered_1.count()

-- Получим коллекцию тегов
all_tags_post_1 = post_1.tags.all()
all_tags_post_1

-- ЛУКАПЫ!

--contains - LIKE '%...%' 
-- icontains - LIKE '%...%' регистронезависимо

ЛОВУШКА!!!!!!
Post.objects.filter(title__contains="Плюмбус").count()
Post.objects.filter(title__icontains="плюмбус").count() - 0 потому что SQLITE не умеет в регистронезависимый поиск, а PostgreSQL умеет

Post.objects.filter(title__iregex="плюмбус").count()
Post.objects.filter(title__startswith="Я ").count()   ----- 'Я %'

ЧИСЛА
__gt - больше
__gte - больше или равно
__lt - меньше
__lte - меньше или равно
__range - между (включительно)

Post.objects.filter(views__gt=1000).count() -9
Post.objects.filter(views__lte=500).count() - 4
Post.objects.filter(views__range=(500, 1500)).count() - 11

--- IN
Посмотрим все категории
Category.objects.all()

Посты из этих категорий 
Наука без страховки
Полевые приключения


Post.objects.filter(title__in=["Плюмбус прошёл техосмотр. Дом — нет", "Жители аккумулятора попросили отпуск. Пришлось ехать на автобусе"]).count() - 2

Post.objects.filter(category__name__in=["Наука без страховки", "Полевые приключения"]).count() - 10

Post.objects.filter(tags__slug__in=["семья", "джерри"]).count() - 7
"""
"""
from django.db.models import Q
операторы
| - ИЛИ
& - И
~ - НЕ
Post.objects.filter(
    Q(title__iregex="дом") | Q(text__iregex="дом")
    ).count()  # 10




Post.objects.filter(
    Q(author="Рик Санчес") | Q(author="Морти Смит")
    ).count()  # 10

Post.objects.filter(
    ~Q(status=Post.Status.DRAFT)
    ).count()  # 18

Post.objects.filter(
    # У ЛОГИЧЕСКОГО И - ВЫШЕ ПРИОРИТЕТ, ОДНАКО СКОБОЧКИ, РЕШАЮТ!
    # МЫ ИЖЕМ ОПУБЛИКОВАНО И ОДНО ИЗ (ЛИБО ВИДЕЛИ БОЛЕЕ 1500 РАЗ, ЛИБО РЕЙТИНГ 3)
    Q(status=Post.Status.PUBLISHED) & (Q(views__gte=1500) | Q(rating=3))
).count()  # 9


# ПОСТЫ СО СЛАГОМ "family-disasters" И НЕ АВТОРОМ "Джерри Смит"
Post.objects.filter(
    Q(category__slug="family-disasters") & ~Q(author="Джерри Смит")
).count()  # 3

# ПОСТЫ С ТЕГАМИ "семья" ИЛИ "энергия" И ВИДЕЛИ БОЛЕЕ 1000 РАЗ
Post.objects.filter(
    (Q(tags__slug="семья") | Q(tags__slug="энергия")) & Q(views__gte=1000)
).distinct().count()  # 4

# МОЖНО СДЕЛАТЬ НАКОПЛЕНИЕ

posts = Post.objects.all()

new_filter = ~Q(status=Post.Status.DRAFT)

new_filter_2 = Q(views__gte=1500) | Q(rating=3)

posts.filter(new_filter & new_filter_2).count()  # 9

################


# F1: сравнить две колонки одной строки
Post.objects.filter(updated_at__gt=F("created_at")).count()   # 6

# F2: атомарный +1 в SQL (без гонки)
Post.objects.filter(slug="plumbus-passed-home-inspection").update(views=F("views") + 1)  # 1 (1842 -> 1843)

# F3: массовый +100 в категории
Post.objects.filter(
    category__slug="science-without-insurance",
    status=Post.Status.PUBLISHED,
).update(views=F("views") + 100)  # 4 строки (сумма 7277 -> 7677)

# F4: поднять рейтинг на +1 тем, у кого < 3
Post.objects.filter(status=Post.Status.PUBLISHED, rating__lt=3).update(rating=F("rating") + 1)  # 11 строк
"""

# Lesson 60 - Вспоминаем лукапы и Q-объекты потом F и aggregate и annotate

"""
Вспомним лукапы
__ - двойное подчеркивание - используется как правило в методе filter для
- указания полей связанных моделей (ForeignKey, ManyToManyField)
- указания условий фильтрации (lookup)

- ЧИСЛОВЫЕ
- gt - больше
- gte - больше или равно
- lt - меньше
- lte - меньше или равно
- range - между (включительно)
- in - в списке
- ТЕКСТОВЫЕ
- contains - LIKE '%...%'
- icontains - LIKE '%...%' регистронезависимо
- startswith - LIKE '...%'
- istartswith - LIKE '...%' регистронезависимо
- endswith - LIKE '%...'
- iendswith - LIKE '%...' регистронезависимо
- regex - LIKE '%...%' регистрозависимо
- iregex - LIKE '%...%' регистронезависимо
-


# Начнем с простого
Запуск в режиме shell_plus с флагом SQL
python manage.py shell_plus --print-sql

1. Получить ВСЕ посты где category__name="Полевые приключения"
posts = Post.objects.filter(category__name="Полевые приключения")
posts = Post.objects.filter(category__name__icontains="приключен")
posts = Post.objects.filter(category__name__icontains="приключен").filter(status=Post.Status.PUBLISHED)

post_filtered_1 = Post.objects.filter(category__name__icontains="приключен")
post_filtered_2 = post_filtered_1.filter(status=Post.Status.PUBLISHED)

post_filtered_2

# Цепочка фильтров всегда дает AND - логическое И
Но, нам может потребоваться логические ИЛИ - НЕ
Или вообще комбинация условий.
Тут действуют правила булевой логики
() - скобки решают приоритет
~ - НЕ
& - И
| - ИЛИ

Вы можете накпливать это даже через инплейс операторы
|= - к старому условию добавить ИЛИ
&= - к старому условию добавить И
~= - к старому условию добавить НЕ

В начале импортируется Q
from django.db.models import Q

Мы можем создать Q ВНЕ вызова метода фильтра так и в нем.
Это удобно когда условий фильтраций много и они могут быть не сразу все известны.

Действует эффект накопления

Запрос где category__name = Наука без страховки
А так же есть регистронезавис. вхождение "Я" в заголовок или текст поста

ПЕРВЫЙ ВАРИАНТ - все в фильтре
result_1 = Post.objects.filter(
    Q(category__name="Наука без страховки") & (Q
    (title__iregex="я") | Q(text__iregex="я")))

ВТОРОЙ ВАРИАНТ - кьюшки отдельно - потом помещаем в фильтр
result_2 = Post.objects.all()
filter_1 = Q(category__name="Наука без страховки")
filter_2 = Q(title__iregex="я") | Q(text__iregex="я")
result_2.filter(filter_1 & filter_2)

ТРЕТИЙ ВАРИАНТ инплейс операторы

Ошибка потому, что result_3 — это QuerySet, а filter_1 — объект Q. Оператор &= работает между Q и Q, а не между QuerySet и Q.

НЕ РАБОТАЕТ
result_3 = Post.objects.all()
filter_1 = Q(category__name="Наука без страховки")
filter_2 = Q(title__iregex="я") | Q(text__iregex="я")

result_3 &= filter_1
result_3 &= filter_2

РАБОТАЕТ

q_filter = Q()
q_filter &= Q(category__name="Наука без страховки")
q_filter &= Q(title__iregex="я") | Q(text__iregex="я")

result_3 = Post.objects.filter(q_filter)

F запросы (или F поле)

F("имя_поля") — это ссылка на значение столбца прямо внутри таблицы БД. Вместо того чтобы тащить число в Python, считать там и отправлять обратно, Django передаёт вычисление в сам SQL.

Две главные задачи которые решает F
- Автоматное обновление всевозможных счетчиков

БЕЗ F
post.views +=1
post.save() - тут может начаться гонка между потоками и потеря данных

С F
Post.objects.filter(pk=1).update(views=F("views") + 1)

- Сравнение колонки с колонкой не добывая их в Python

Post.objects.filter(updated_at__gt=F("created_at")) — найти посты, которые редактировались после публикации.


================ ПРАКТИКА
ПОСТ id 10 + просмотров на 1
Post.objects.filter(pk=10).update(views=F("views") + 1)

Ищем пост где дата обновления больше даты создания
Post.objects.filter(updated_at__gt=F("created_at"))

Арифметика прямо в фильтре. Просмотров больше чем рейтинг * 500
Post.objects.filter(views__gt=F("rating") * 500)


=========== ANNOTATE и AGGREGATE
- aggregate - агрегатные функции, возвращает словарь с одним значением
- annotate - агрегатные функции, возвращает QuerySet с добавленным значением

AGGREGATE
from django.db.models import Avg, Max, Min, Sum, Count

# Сколько всего просмотров, среднее и максиумум среди опубликованных постов?
stats = Post.objects.filter(status="published").aggregate(
    total_views=Sum("views"),
    avg_views=Avg("views"),
    max_views=Max("views")
)

# Возвращает ОБЫЧНЫЙ словарь. Это плюс.
И минус. Работа закончилась. На него не применишь фильтры, сортировку и т.д. Это просто словарь с одним значением.

# ANNOTATE
Возьмем категории. Схлопним их по постам и посчитаем сколько там постов в каждой категории

Приклеиваем к каждой категории новое виртуальное поле posts_count, которое содержит количество постов в этой категории.

categories = Category.objects.annotate(
posts_count=Count("posts"),
total_views=Sum("posts__views")).order_by("-posts_count")

categories[0].total_views - сколько всего просмотров у постов в категории с наибольшим количеством постов
categories[0].name
"""
