import json

from django.conf import settings
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404, render

from core.forms import SearchForm
from core.models import PostsModel, TagsModel


def home(request):
    context = {
        "count_users": User.objects.filter(is_superuser=False).count(),
        "count_posts": PostsModel.objects.count(),
    }
    return render(request, "home.html", context=context)

def posts(request):
    """Страница со всеми имеющимися публикациями"""
    posts_list = (
        PostsModel.objects
            .select_related("author", "author__profile")
            .annotate(total_rating=Sum("votes__value"))
            .order_by('-created_at')
    )
    paginator = Paginator(posts_list, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    context = { "posts": page_obj }
    return render(request, "pages/posts.html", context=context)

def all_users(request):
    """Страница со всеми юзерами"""
    all_users_list = (
        User.objects
            .filter(is_superuser=False)
            .select_related("profile")
            .order_by('username')
    )
    paginator = Paginator(all_users_list, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    context = {"users": page_obj}
    return render(request, "pages/all_users.html", context=context)

def search(request):
    """Поиск по тексту в заголовке, автору и/ли одному или несколько тегов"""
    search_form = SearchForm(request.GET or None)
    results = PostsModel.objects.none()
    is_search = bool(request.GET)
    if search_form.is_valid():
        title = search_form.cleaned_data.get('title', '').strip()
        author = search_form.cleaned_data.get('author', '').strip()
        tag = search_form.cleaned_data.get('tag')
        if title or tag or author:
            results = (
                PostsModel.objects
                    .select_related("author", "author__profile")
                    .prefetch_related("tags")
            )
            if title:
                results = results.filter(title__icontains=title)
            if tag:
                for t in tag:
                    results = results.filter(tags=t)
                results = results.distinct()
                # results = results.filter(tags=tag).distinct()
            if author:
                results = results.filter(Q(author__username=author))
    paginator = Paginator(results, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    context = {
        "search_form": search_form,
        "results": page_obj,
        "is_search": is_search,
        "count_posts": results.count()
    }
    return render(request, 'pages/search.html', context)

def about(request):
    """Статичная страница с информацией "обо мне" """
    try:
        # with open((Path(__file__).parent.parent) / 'static/json/about.json', 'r', encoding="UTF-8") as f:
        with open(
            settings.BASE_DIR / "core" / "static" / "json" / "about.json"
        ) as f:
            context = json.load(f)
    except FileNotFoundError:
        context = {}
    return render(request, "pages/about.html", context=context)

def tag_detail(request, slug):
    """Страница с деталями тега"""
    tag = get_object_or_404 (
        TagsModel, slug=slug
    )
    posts = (
        PostsModel.objects
            .select_related("author", "author__profile") # автора на странице и ссылка на профиль
            .prefetch_related("tags") # полезно если вывожу все теги на страницк
            .order_by("-created_at")
    )
    posts = posts.filter(tags=tag)
    paginator = Paginator(posts, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    context = {"tag": tag, "posts": page_obj}
    return render(request, "pages/tag_detail.html", context=context)
