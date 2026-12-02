from django.shortcuts import render, redirect, get_object_or_404
from core.forms import ProfileCreationForm
from core.models import PostsModel, ProfileModel
from django.contrib.auth.decorators import login_required
# Create your views here.
@login_required
def profile_edit(request):
    """
    Создание профиля пользователя
    """
    # if hasattr(request.user, 'profile'):
    #     return redirect('home')
    profile, created = ProfileModel.objects.get_or_create(
        user=request.user
    )
    if request.method == "POST":
        profile_form = ProfileCreationForm(request.POST)
        if profile_form.is_valid():
            # если models.ModelForm
            # profile = profile_form.save(commit=False)
            # profile.user = request.user
            # profile.save()
            profile.phone_number = profile_form.cleaned_data["phone_number"].strip()
            profile.telegram = profile_form.cleaned_data["telegram"].strip()
            profile.about_self = profile_form.cleaned_data["about_self"].strip()
            profile.save()
            return redirect("profile_user", slug=profile.slug)
    else:
        initial_data = {
            'phone_number': profile.phone_number,
            'telegram': profile.telegram,
            'about_self': profile.about_self,
        }
        profile_form = ProfileCreationForm(initial=initial_data)
    return render(request, "profile/profile_create.html", {"profile_form": profile_form})

def profile_user(request, slug):
    """
    Профиль пользователя
    """
    profile = get_object_or_404(ProfileModel, slug=slug)
    profile_user = profile.user
    posts = PostsModel.objects.filter(author_id=profile_user.id)
    context = {
        "profile_user": profile_user, "profile": profile, "posts": posts
    }
    return render(request, "profile/profile_user.html", context=context)

