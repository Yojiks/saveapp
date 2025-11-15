from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import CategoryViewSet, ExpenseViewSet
from .views import RegisterAPIView
from .views import (
    PasswordResetAPIView,
    PasswordResetConfirmAPIView,
)

router = DefaultRouter()
router.register(r"categories", CategoryViewSet, basename="category")
router.register(r"expenses", ExpenseViewSet, basename="expense")

urlpatterns = [
    path("", include(router.urls)),
    path("auth/register/", RegisterAPIView.as_view(), name="api_register"),
    path("auth/password_reset/", PasswordResetAPIView.as_view(), name="api_password_reset"),
    path("auth/password_reset_confirm/", PasswordResetConfirmAPIView.as_view(), name="api_password_reset_confirm"),
]
