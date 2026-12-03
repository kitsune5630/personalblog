from django.contrib import messages
from core.forms import PostCreationForm, CommentForm
from core.models import PostsModel, TagsModel
from django.utils import timezone
from django.shortcuts import render, redirect, get_object_or_404
from django.core.exceptions import PermissionDenied
from django.contrib.auth.decorators import login_required

# альтернатива для #if not request.user...
# @login_required
# def post_comment(request, slug):
#     ...

def post_detail(request, slug):
    """
    Детали поста
    """
    # post = get_object_or_404(PostsModel, slug=slug)

    post = get_object_or_404(
        PostsModel.objects
            .select_related("author", "author__profile")
            .prefetch_related("tags"),
        slug=slug
    )

    comments = (
        post.comments
            .select_related("author")
            .order_by('created_at')
    )
    if request.method == "POST":
        if not request.user.is_authenticated:
            messages.info(request, "Войдите, чтобы написать комментарий")
            return redirect("login")
            # return HttpResponseForbidden("Войдите, чтобы написать комментарий")
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
            return redirect("post_detail", slug=slug)
    else:
        comment_form = CommentForm()
    context = {
        "post": post, "comments": comments, "comment_form":comment_form
    }
    return render(request, "posts/post_detail.html", context=context)

    #return render(request, "posts/post_detail.html", {"post": post})

@login_required
def post_edit(request, slug):
    """
    Редактирование поста
    """
    
    post = get_object_or_404(PostsModel, slug=slug)

    if post.author != request.user:
        raise PermissionDenied("Нет прав на редактирование")
        # or Http404
    # AnonymousUser
    if request.method == "POST":
        post_editform = PostCreationForm(request.POST)
        if post_editform.is_valid():
            post.tags.clear()
            # test later \|/
            # tags = [TagsModel.objects.get_or_create(name=n)[0] for n in tag_names]
            # post.tags.set(tags)
            post.title = post_editform.cleaned_data["title"].strip()
            post.text = post_editform.cleaned_data["text"].strip()
            post.changed_at = timezone.now()
            tags_string = post_editform.cleaned_data.get('tags_input', '')
            if tags_string:
                tag_names = tags_string.split()
                for tag_name in tag_names:
                    tag, created = TagsModel.objects.get_or_create(name=tag_name)
                    post.tags.add(tag)
            post.save()
            return redirect("post_detail", slug=slug)
    else:
        initial_data = {
            'title': post.title,
            'text': post.text,
            'tags_input': " ".join([tag.name for tag in post.tags.all()])
        }
        post_editform = PostCreationForm(initial=initial_data)
    return render(request, "posts/post_edit.html", {"post_editform": post_editform})

@login_required
def post_create(request):
    """
    Создание поста
    """
    if request.method == "POST":
        post_createform = PostCreationForm(request.POST)
        if post_createform.is_valid():
            title = post_createform.cleaned_data["title"].strip()
            text = post_createform.cleaned_data["text"].strip()
            author = request.user
            tags_string = post_createform.cleaned_data.get('tags_input', '')
            post = PostsModel.objects.create(
                title=title, text=text, author=author
            )
            if tags_string:
                tag_names = tags_string.split()
                for tag_name in tag_names:
                    tag, created = TagsModel.objects.get_or_create(name=tag_name)
                    
                    post.tags.add(tag)
            messages.success(request, "Пост успешно создан!")
            return redirect("post_detail", slug=post.slug)
    else:
        post_createform = PostCreationForm()
    context = {"form": post_createform }
    return render(request, "posts/post_create.html", context=context)

def success_post_create(request):
    """
    Успешное создание поста
    """
    return render(request, "posts/success_post_create.html")
