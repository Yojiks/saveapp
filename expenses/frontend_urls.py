from django.urls import path
from . import templates_views

urlpatterns = [
    path("", templates_views.dashboard, name="dashboard"),
    path("expenses/add/", templates_views.expense_form, name="expense_add"),
    path("categories/", templates_views.categories_list, name="categories_list"),
    path("login/", templates_views.login_view, name="login"),
]
