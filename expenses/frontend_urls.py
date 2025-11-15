from django.urls import path
from . import templates_views

urlpatterns = [
    path("", templates_views.dashboard, name="dashboard"),
    path("expenses/add/", templates_views.expense_form, name="expense_add"),
    path("categories/", templates_views.categories_list, name="categories_list"),
    path("categories/add/", templates_views.category_form, name="category_add"),
    path("categories/<int:pk>/edit/", templates_views.category_form, name="category_edit"),
    path("login/", templates_views.login_view, name="login"),
    path("logout/", templates_views.logout_view, name="logout"),
    path("register/", templates_views.register_view, name="register"),
    path("password_reset/", templates_views.password_reset_view, name="password_reset"),
    path("password_reset_confirm/", templates_views.password_reset_confirm_view, name="password_reset_confirm"),
]
