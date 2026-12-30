from django.contrib import admin
from django.urls import path
from blog import views

from django.conf import settings
from django.conf.urls.static import static

from debug_toolbar.toolbar import debug_toolbar_urls

from django.contrib.auth.views import LoginView, LogoutView

urlpatterns = [
    path("admin/", admin.site.urls),

    # Маршруты для входа и выхода из системы
    path("logout/", LogoutView.as_view(), name="logout"),
    path("login/", LoginView.as_view(
        template_name="blog/login.html",
        extra_context={"title": "Вход в систему"},
    ), name="login"),
    path("", views.index, name="home"),
    # Основной маршрут с блогом и поисками
    path("posts/", views.post_list, name="post_list"),
    # Два маршрута - вероятно один останется?)
    path("posts/<int:post_id>/", views.post_detail, name="post_detail"),
    path(
        "posts/by-slug/<slug:post_slug>/", views.post_detail, name="post_detail_by_slug"
    ),
    # Маршрут для обновления ОДНОЙ карточки через AJAX HTMX
    path(
        "posts/card/<slug:post_slug>/",
        views.post_card_fragment,
        name="post_card_fragment",
    ),
    path("lab/filters/", views.lab_filters, name="lab_filters"),

    # Учебный пример (форма редактирования комментария БЕЗ Django Forms)
    path("comments/<int:comment_id>/edit/", views.comment_edit, name="comment_edit"),

    # Маршрут создания поста
    path("posts/create/", views.post_create, name="post_create"),
    # Маршрут редактирования поста
    path("posts/by-slug/<slug:post_slug>/edit/", views.post_edit, name="post_edit"),
]

# Если включен DEBUG, то подключаем статические файлы и медиа-файлы
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    # Подключаем маршруты для DDT
    urlpatterns += debug_toolbar_urls()
