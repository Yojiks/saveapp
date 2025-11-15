from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import CategoryViewSet, ExpenseViewSet
from .views import RegisterAPIView

router = DefaultRouter()
router.register(r"categories", CategoryViewSet, basename="category")
router.register(r"expenses", ExpenseViewSet, basename="expense")

urlpatterns = [
    path("", include(router.urls)),
    path("auth/register/", RegisterAPIView.as_view(), name="api_register"),
]
