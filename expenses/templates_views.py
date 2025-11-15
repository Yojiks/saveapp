from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.forms import AuthenticationForm


def dashboard(request):
    return render(request, "expenses/dashboard.html")


def expense_form(request):
    return render(request, "expenses/expense_form.html")


def categories_list(request):
    return render(request, "expenses/categories_list.html")


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect("dashboard")
    return render(request, "expenses/login.html")


def register_view(request):
    return render(request, "expenses/register.html")


def password_reset_view(request):
    return render(request, "expenses/password_reset.html")


def password_reset_confirm_view(request):
    return render(request, "expenses/password_reset_confirm.html")


def category_form(request, pk=None):
    return render(request, "expenses/category_form.html", {"category_id": pk})
