from core.forms import CustomAuthenticationForm, CustomUserCreationform
from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect, get_object_or_404

def registration(request):
    """
    Поведение при запросе страницы "Регистрация"
    добавлена таблица для юзера с уникальными полями
    """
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
    form = CustomAuthenticationForm(data=request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            username = form.cleaned_data["username"].strip()
            password = form.cleaned_data["password"]
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect("success_login")
    return render(request, "registration/login.html", {'form': form})


# class MyLoginView(LoginView):
    """
    Кастом логин вьюха
    """
    template_name = 'registration/login.html'
    authentication_form = CustomAuthenticationForm 

def success_login(request):
    """
    Вывод страницы при успешном входе
    """
    return render(request, "registration/success_login.html")
