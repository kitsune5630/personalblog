from core.forms import CustomAuthenticationForm, CustomUserCreationform
from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.http import url_has_allowed_host_and_scheme
from django.conf import settings

def registration(request):
    """Регистрация пользователя через стандартную модель User"""
    if request.method == "POST":
        user_registrationform = CustomUserCreationform(request.POST)
        if user_registrationform.is_valid():
            user = user_registrationform.save()
            login(request, user)
            return redirect("profile_edit")
    else:
        user_registrationform = CustomUserCreationform()
    context = {"form": user_registrationform}
    return render(request, "registration/registration.html", context=context)

def login_view(request):
    """Страница с входом/аутентификацией пользователя"""
    form = CustomAuthenticationForm(data=request.POST or None)
    next_url = request.POST.get("next") or request.GET.get("next") or ""

    if request.method == "POST":
        if form.is_valid():
            username = form.cleaned_data["username"].strip()
            password = form.cleaned_data["password"]
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)

                if next_url and url_has_allowed_host_and_scheme(
                    url=next_url,
                    allowed_hosts={request.get_host()},
                    require_https=request.is_secure()
                ):
                    return redirect(next_url)
                return redirect(settings.LOGIN_REDIRECT_URL)
    return render(request, "registration/login.html", {'form': form, 'next': next_url})

# def success_login(request):
#     """
#     Вывод страницы при успешном входе
#     """
#     return render(request, "registration/success_login.html")

# class MyLoginView(LoginView):
#     """
#     Кастом логин вьюха
#     """
#     template_name = 'registration/login.html'
#     authentication_form = CustomAuthenticationForm 
