from django.shortcuts import render
from rest_framework import viewsets, permissions, filters
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Category, Expense
from .serializers import CategorySerializer, ExpenseSerializer
from .permissions import IsOwner
from rest_framework import status
from rest_framework.views import APIView
from .serializers import UserSerializer
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken


class CategoryViewSet(viewsets.ModelViewSet):
	queryset = Category.objects.all()
	serializer_class = CategorySerializer
	permission_classes = [permissions.IsAuthenticated, IsOwner]
	filter_backends = [filters.SearchFilter]
	search_fields = ["name"]

	def get_queryset(self):
		return Category.objects.filter(user=self.request.user)


class ExpenseViewSet(viewsets.ModelViewSet):
	queryset = Expense.objects.all()
	serializer_class = ExpenseSerializer
	permission_classes = [permissions.IsAuthenticated, IsOwner]
	filter_backends = [filters.OrderingFilter, filters.SearchFilter]
	ordering_fields = ["date", "amount"]
	search_fields = ["description"]

	def get_queryset(self):
		qs = Expense.objects.filter(user=self.request.user).select_related(
			"category"
		)
		# Поддержка простых фильтров по датам и категориям
		date_from = self.request.query_params.get("date_from")
		date_to = self.request.query_params.get("date_to")
		cat = self.request.query_params.get("category")
		if date_from:
			qs = qs.filter(date__gte=date_from)
		if date_to:
			qs = qs.filter(date__lte=date_to)
		if cat:
			qs = qs.filter(category_id=cat)
		return qs

	def perform_create(self, serializer):
		serializer.save(user=self.request.user)

	@action(detail=False, methods=["get"])
	def by_category(self, request):
		# Пример простого агрегированного отчёта
		from django.db.models import Sum

		qs = (
			self.get_queryset()
			.values("category__id", "category__name")
			.annotate(total=Sum("amount"))
			.order_by("-total")
		)
		return Response(qs)


class RegisterAPIView(APIView):
	permission_classes = [AllowAny]

	def post(self, request):
		serializer = UserSerializer(data=request.data)
		serializer.is_valid(raise_exception=True)
		user = serializer.save()
		# Generate JWT tokens for the new user
		refresh = RefreshToken.for_user(user)
		return Response(
			{
				"user": UserSerializer(user).data,
				"access": str(refresh.access_token),
				"refresh": str(refresh),
			},
			status=status.HTTP_201_CREATED,
		)
