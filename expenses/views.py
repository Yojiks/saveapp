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
from django.contrib.auth.forms import PasswordResetForm, SetPasswordForm
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_decode
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.template.loader import render_to_string
from django.conf import settings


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

	@action(detail=False, methods=["get"])
	def summary(self, request):
		from django.db.models import Sum

		total = self.get_queryset().aggregate(total=Sum("amount"))
		return Response({"total": total.get("total") or 0})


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


class PasswordResetAPIView(APIView):
	permission_classes = [AllowAny]

	def post(self, request):
		email = request.data.get("email")
		if not email:
			return Response({"detail": "Email is required"}, status=status.HTTP_400_BAD_REQUEST)
		form = PasswordResetForm({"email": email})
		if form.is_valid():
			form.save(
				request=request,
				use_https=request.is_secure(),
				email_template_name="expenses/password_reset_email.txt",
			)
			return Response({"detail": "Password reset e-mail has been sent."})
		return Response({"detail": "Invalid email"}, status=status.HTTP_400_BAD_REQUEST)


class PasswordResetConfirmAPIView(APIView):
	permission_classes = [AllowAny]

	def post(self, request):
		uidb64 = request.data.get("uid")
		token = request.data.get("token")
		new_password = request.data.get("new_password")
		if not all([uidb64, token, new_password]):
			return Response({"detail": "uid, token and new_password required"}, status=status.HTTP_400_BAD_REQUEST)
		try:
			uid = urlsafe_base64_decode(uidb64).decode()
			user = get_user_model().objects.get(pk=uid)
		except Exception:
			return Response({"detail": "Invalid uid"}, status=status.HTTP_400_BAD_REQUEST)
		if not default_token_generator.check_token(user, token):
			return Response({"detail": "Invalid token"}, status=status.HTTP_400_BAD_REQUEST)
		form = SetPasswordForm(user, {"new_password1": new_password, "new_password2": new_password})
		if form.is_valid():
			form.save()
			return Response({"detail": "Password has been set."})
		return Response({"errors": form.errors}, status=status.HTTP_400_BAD_REQUEST)
