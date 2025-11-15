import pytest
from django.contrib.auth import get_user_model
from decimal import Decimal
from expenses.serializers import (
    CategorySerializer,
    ExpenseSerializer,
    UserSerializer,
)
from expenses.models import Category, Expense

User = get_user_model()


@pytest.mark.django_db
class TestUserSerializer:
    """Tests for UserSerializer."""

    def test_user_serializer_create(self):
        """Test creating a user via serializer."""
        data = {"username": "newuser", "email": "new@example.com", "password": "pass123"}
        serializer = UserSerializer(data=data)
        assert serializer.is_valid()
        user = serializer.save()
        assert user.username == "newuser"
        assert user.email == "new@example.com"
        assert user.check_password("pass123")

    def test_user_serializer_no_password_in_output(self):
        """Test that password is write-only."""
        user = User.objects.create_user(username="testuser", password="pass123")
        serializer = UserSerializer(user)
        assert "password" not in serializer.data
        assert "username" in serializer.data


@pytest.mark.django_db
class TestCategorySerializer:
    """Tests for CategorySerializer."""

    def test_category_serializer_create(self):
        """Test creating a category via serializer."""
        user = User.objects.create_user(username="cat_user", password="pass123")
        request = type("Request", (), {"user": user})()
        data = {"name": "Food", "color": "#FF5733"}
        serializer = CategorySerializer(data=data, context={"request": request})
        assert serializer.is_valid()
        cat = serializer.save()
        assert cat.user == user
        assert cat.name == "Food"

    def test_category_serializer_validation(self):
        """Test category serializer with valid data."""
        user = User.objects.create_user(username="cat_user2", password="pass123")
        request = type("Request", (), {"user": user})()
        data = {"name": "Travel"}
        serializer = CategorySerializer(data=data, context={"request": request})
        assert serializer.is_valid()

    def test_category_serializer_includes_fields(self):
        """Test that serializer includes all required fields."""
        user = User.objects.create_user(username="cat_user3", password="pass123")
        cat = Category.objects.create(user=user, name="Food")
        serializer = CategorySerializer(cat)
        assert "id" in serializer.data
        assert "name" in serializer.data
        assert "color" in serializer.data
        assert "created_at" in serializer.data

    def test_category_serializer_read_only_fields(self):
        """Test that id and created_at are read-only."""
        user = User.objects.create_user(username="cat_user4", password="pass123")
        request = type("Request", (), {"user": user})()
        data = {"id": 999, "name": "Food", "created_at": "2025-01-01T00:00:00Z"}
        serializer = CategorySerializer(data=data, context={"request": request})
        assert serializer.is_valid()
        cat = serializer.save()
        assert cat.id != 999


@pytest.mark.django_db
class TestExpenseSerializer:
    """Tests for ExpenseSerializer."""

    def test_expense_serializer_create(self):
        """Test creating an expense via serializer."""
        user = User.objects.create_user(username="exp_user", password="pass123")
        cat = Category.objects.create(user=user, name="Food")
        request = type("Request", (), {"user": user})()
        data = {
            "category": cat.id,
            "amount": "50.25",
            "currency": "USD",
            "date": "2025-11-15",
            "description": "Lunch",
        }
        serializer = ExpenseSerializer(data=data, context={"request": request})
        assert serializer.is_valid()
        exp = serializer.save()
        assert exp.user == user
        assert exp.amount == Decimal("50.25")

    def test_expense_serializer_amount_validation_positive(self):
        """Test that amount must be positive."""
        data = {
            "category": None,
            "amount": "-10.00",
            "currency": "USD",
            "date": "2025-11-15",
        }
        serializer = ExpenseSerializer(data=data)
        assert not serializer.is_valid()
        assert "amount" in serializer.errors

    def test_expense_serializer_amount_validation_zero(self):
        """Test that amount must be greater than zero."""
        data = {
            "category": None,
            "amount": "0.00",
            "currency": "USD",
            "date": "2025-11-15",
        }
        serializer = ExpenseSerializer(data=data)
        assert not serializer.is_valid()
        assert "amount" in serializer.errors

    def test_expense_serializer_read_only_fields(self):
        """Test that user is read-only."""
        user = User.objects.create_user(username="exp_user2", password="pass123")
        cat = Category.objects.create(user=user, name="Food")
        request = type("Request", (), {"user": user})()
        other_user = User.objects.create_user(username="other", password="pass123")
        data = {
            "user": other_user.id,
            "category": cat.id,
            "amount": "50.00",
            "currency": "USD",
            "date": "2025-11-15",
        }
        serializer = ExpenseSerializer(data=data, context={"request": request})
        assert serializer.is_valid()
        exp = serializer.save()
        assert exp.user == user  # Should use request.user, not data

    def test_expense_serializer_includes_fields(self):
        """Test that serializer includes all fields."""
        user = User.objects.create_user(username="exp_user3", password="pass123")
        exp = Expense.objects.create(
            user=user,
            amount=Decimal("50.00"),
            currency="USD",
            date="2025-11-15",
        )
        serializer = ExpenseSerializer(exp)
        assert "id" in serializer.data
        assert "user" in serializer.data
        assert "amount" in serializer.data
        assert "currency" in serializer.data
        assert "date" in serializer.data
        assert "created_at" in serializer.data
