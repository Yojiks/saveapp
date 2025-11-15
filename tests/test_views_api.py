import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from decimal import Decimal
from expenses.models import Category, Expense

User = get_user_model()


@pytest.mark.django_db
class TestCategoryViewSet:
    """Tests for Category API endpoints."""

    def test_list_categories_authenticated(self):
        """Test listing categories for authenticated user."""
        user = User.objects.create_user(username="user1", password="pass123")
        Category.objects.create(user=user, name="Food")
        Category.objects.create(user=user, name="Travel")
        client = APIClient()
        client.force_authenticate(user=user)
        resp = client.get("/api/categories/")
        assert resp.status_code == 200
        assert len(resp.json()) == 2

    def test_list_categories_unauthenticated(self):
        """Test that unauthenticated users cannot list categories."""
        client = APIClient()
        resp = client.get("/api/categories/")
        assert resp.status_code == 403

    def test_list_categories_user_isolation(self):
        """Test that users only see their own categories."""
        user1 = User.objects.create_user(username="user1", password="pass123")
        user2 = User.objects.create_user(username="user2", password="pass123")
        Category.objects.create(user=user1, name="Food")
        Category.objects.create(user=user2, name="Travel")
        client = APIClient()
        client.force_authenticate(user=user1)
        resp = client.get("/api/categories/")
        assert len(resp.json()) == 1
        assert resp.json()[0]["name"] == "Food"

    def test_create_category(self):
        """Test creating a category."""
        user = User.objects.create_user(username="user1", password="pass123")
        client = APIClient()
        client.force_authenticate(user=user)
        data = {"name": "Food", "color": "#FF5733"}
        resp = client.post("/api/categories/", data, format="json")
        assert resp.status_code == 201
        assert resp.json()["name"] == "Food"
        assert Category.objects.filter(user=user, name="Food").exists()

    def test_create_category_duplicate_per_user(self):
        """Test that duplicate category names are rejected per user."""
        user = User.objects.create_user(username="user1", password="pass123")
        Category.objects.create(user=user, name="Food")
        client = APIClient()
        client.force_authenticate(user=user)
        data = {"name": "Food"}
        # IntegrityError should be raised on POST
        with pytest.raises(Exception):  # IntegrityError or similar
            resp = client.post("/api/categories/", data, format="json")

    def test_retrieve_category(self):
        """Test retrieving a specific category."""
        user = User.objects.create_user(username="user1", password="pass123")
        cat = Category.objects.create(user=user, name="Food")
        client = APIClient()
        client.force_authenticate(user=user)
        resp = client.get(f"/api/categories/{cat.id}/")
        assert resp.status_code == 200
        assert resp.json()["name"] == "Food"

    def test_retrieve_other_user_category_denied(self):
        """Test that users cannot access other users' categories."""
        user1 = User.objects.create_user(username="user1", password="pass123")
        user2 = User.objects.create_user(username="user2", password="pass123")
        cat = Category.objects.create(user=user1, name="Food")
        client = APIClient()
        client.force_authenticate(user=user2)
        resp = client.get(f"/api/categories/{cat.id}/")
        # Returns 404 because queryset is filtered by user (get_queryset)
        assert resp.status_code == 404

    def test_update_category(self):
        """Test updating a category."""
        user = User.objects.create_user(username="user1", password="pass123")
        cat = Category.objects.create(user=user, name="Food")
        client = APIClient()
        client.force_authenticate(user=user)
        data = {"name": "Groceries"}
        resp = client.patch(f"/api/categories/{cat.id}/", data, format="json")
        assert resp.status_code == 200
        cat.refresh_from_db()
        assert cat.name == "Groceries"

    def test_delete_category(self):
        """Test deleting a category."""
        user = User.objects.create_user(username="user1", password="pass123")
        cat = Category.objects.create(user=user, name="Food")
        client = APIClient()
        client.force_authenticate(user=user)
        resp = client.delete(f"/api/categories/{cat.id}/")
        assert resp.status_code == 204
        assert not Category.objects.filter(id=cat.id).exists()

    def test_search_categories(self):
        """Test searching categories by name."""
        user = User.objects.create_user(username="user1", password="pass123")
        Category.objects.create(user=user, name="Food")
        Category.objects.create(user=user, name="Travel")
        client = APIClient()
        client.force_authenticate(user=user)
        resp = client.get("/api/categories/?search=Food")
        assert resp.status_code == 200
        assert len(resp.json()) == 1
        assert resp.json()[0]["name"] == "Food"


@pytest.mark.django_db
class TestExpenseViewSet:
    """Tests for Expense API endpoints."""

    def test_list_expenses_authenticated(self):
        """Test listing expenses for authenticated user."""
        user = User.objects.create_user(username="user1", password="pass123")
        cat = Category.objects.create(user=user, name="Food")
        Expense.objects.create(
            user=user,
            category=cat,
            amount=Decimal("50.00"),
            currency="USD",
            date="2025-11-15",
        )
        client = APIClient()
        client.force_authenticate(user=user)
        resp = client.get("/api/expenses/")
        assert resp.status_code == 200
        assert len(resp.json()) == 1

    def test_list_expenses_unauthenticated(self):
        """Test that unauthenticated users cannot list expenses."""
        client = APIClient()
        resp = client.get("/api/expenses/")
        assert resp.status_code == 403

    def test_create_expense(self):
        """Test creating an expense."""
        user = User.objects.create_user(username="user1", password="pass123")
        cat = Category.objects.create(user=user, name="Food")
        client = APIClient()
        client.force_authenticate(user=user)
        data = {
            "category": cat.id,
            "amount": "50.25",
            "currency": "USD",
            "date": "2025-11-15",
            "description": "Lunch",
        }
        resp = client.post("/api/expenses/", data, format="multipart")
        assert resp.status_code == 201
        assert resp.json()["amount"] == "50.25"

    def test_create_expense_negative_amount(self):
        """Test that negative amounts are rejected."""
        user = User.objects.create_user(username="user1", password="pass123")
        cat = Category.objects.create(user=user, name="Food")
        client = APIClient()
        client.force_authenticate(user=user)
        data = {
            "category": cat.id,
            "amount": "-50.00",
            "currency": "USD",
            "date": "2025-11-15",
        }
        resp = client.post("/api/expenses/", data, format="multipart")
        assert resp.status_code == 400

    def test_retrieve_expense(self):
        """Test retrieving a specific expense."""
        user = User.objects.create_user(username="user1", password="pass123")
        cat = Category.objects.create(user=user, name="Food")
        exp = Expense.objects.create(
            user=user,
            category=cat,
            amount=Decimal("50.00"),
            currency="USD",
            date="2025-11-15",
        )
        client = APIClient()
        client.force_authenticate(user=user)
        resp = client.get(f"/api/expenses/{exp.id}/")
        assert resp.status_code == 200
        assert resp.json()["amount"] == "50.00"

    def test_update_expense(self):
        """Test updating an expense."""
        user = User.objects.create_user(username="user1", password="pass123")
        cat = Category.objects.create(user=user, name="Food")
        exp = Expense.objects.create(
            user=user,
            category=cat,
            amount=Decimal("50.00"),
            currency="USD",
            date="2025-11-15",
        )
        client = APIClient()
        client.force_authenticate(user=user)
        data = {"amount": "60.00"}
        resp = client.patch(f"/api/expenses/{exp.id}/", data, format="json")
        assert resp.status_code == 200
        exp.refresh_from_db()
        assert exp.amount == Decimal("60.00")

    def test_delete_expense(self):
        """Test deleting an expense."""
        user = User.objects.create_user(username="user1", password="pass123")
        exp = Expense.objects.create(
            user=user,
            amount=Decimal("50.00"),
            currency="USD",
            date="2025-11-15",
        )
        client = APIClient()
        client.force_authenticate(user=user)
        resp = client.delete(f"/api/expenses/{exp.id}/")
        assert resp.status_code == 204
        assert not Expense.objects.filter(id=exp.id).exists()

    def test_by_category_action(self):
        """Test the by_category aggregation action."""
        user = User.objects.create_user(username="user1", password="pass123")
        food_cat = Category.objects.create(user=user, name="Food")
        travel_cat = Category.objects.create(user=user, name="Travel")
        Expense.objects.create(
            user=user,
            category=food_cat,
            amount=Decimal("50.00"),
            currency="USD",
            date="2025-11-15",
        )
        Expense.objects.create(
            user=user,
            category=food_cat,
            amount=Decimal("25.00"),
            currency="USD",
            date="2025-11-16",
        )
        Expense.objects.create(
            user=user,
            category=travel_cat,
            amount=Decimal("100.00"),
            currency="USD",
            date="2025-11-17",
        )
        client = APIClient()
        client.force_authenticate(user=user)
        resp = client.get("/api/expenses/by_category/")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 2
        # Travel should be first (highest total)
        assert data[0]["category__name"] == "Travel"
        assert float(data[0]["total"]) == 100.0

    def test_summary_action(self):
        """Test the summary aggregation action."""
        user = User.objects.create_user(username="user1", password="pass123")
        cat = Category.objects.create(user=user, name="Food")
        Expense.objects.create(
            user=user,
            category=cat,
            amount=Decimal("50.00"),
            currency="USD",
            date="2025-11-15",
        )
        Expense.objects.create(
            user=user,
            category=cat,
            amount=Decimal("25.00"),
            currency="USD",
            date="2025-11-16",
        )
        client = APIClient()
        client.force_authenticate(user=user)
        resp = client.get("/api/expenses/summary/")
        assert resp.status_code == 200
        total = float(resp.json().get("total", 0))
        assert total == 75.0

    def test_filter_expenses_by_date(self):
        """Test filtering expenses by date range."""
        user = User.objects.create_user(username="user1", password="pass123")
        Expense.objects.create(
            user=user,
            amount=Decimal("10.00"),
            currency="USD",
            date="2025-11-10",
        )
        Expense.objects.create(
            user=user,
            amount=Decimal("20.00"),
            currency="USD",
            date="2025-11-15",
        )
        Expense.objects.create(
            user=user,
            amount=Decimal("30.00"),
            currency="USD",
            date="2025-11-20",
        )
        client = APIClient()
        client.force_authenticate(user=user)
        resp = client.get(
            "/api/expenses/?date_from=2025-11-12&date_to=2025-11-18"
        )
        assert resp.status_code == 200
        assert len(resp.json()) == 1
        assert float(resp.json()[0]["amount"]) == 20.0

    def test_filter_expenses_by_category(self):
        """Test filtering expenses by category."""
        user = User.objects.create_user(username="user1", password="pass123")
        food_cat = Category.objects.create(user=user, name="Food")
        travel_cat = Category.objects.create(user=user, name="Travel")
        Expense.objects.create(
            user=user,
            category=food_cat,
            amount=Decimal("50.00"),
            currency="USD",
            date="2025-11-15",
        )
        Expense.objects.create(
            user=user,
            category=travel_cat,
            amount=Decimal("100.00"),
            currency="USD",
            date="2025-11-16",
        )
        client = APIClient()
        client.force_authenticate(user=user)
        resp = client.get(f"/api/expenses/?category={food_cat.id}")
        assert resp.status_code == 200
        assert len(resp.json()) == 1
        assert float(resp.json()[0]["amount"]) == 50.0

    def test_search_expenses(self):
        """Test searching expenses by description."""
        user = User.objects.create_user(username="user1", password="pass123")
        Expense.objects.create(
            user=user,
            amount=Decimal("50.00"),
            currency="USD",
            date="2025-11-15",
            description="Lunch at restaurant",
        )
        Expense.objects.create(
            user=user,
            amount=Decimal("100.00"),
            currency="USD",
            date="2025-11-16",
            description="Flight ticket",
        )
        client = APIClient()
        client.force_authenticate(user=user)
        resp = client.get("/api/expenses/?search=lunch")
        assert resp.status_code == 200
        assert len(resp.json()) == 1
        assert "restaurant" in resp.json()[0]["description"]

    def test_expense_user_isolation(self):
        """Test that users cannot access other users' expenses."""
        user1 = User.objects.create_user(username="user1", password="pass123")
        user2 = User.objects.create_user(username="user2", password="pass123")
        exp = Expense.objects.create(
            user=user1,
            amount=Decimal("50.00"),
            currency="USD",
            date="2025-11-15",
        )
        client = APIClient()
        client.force_authenticate(user=user2)
        resp = client.get(f"/api/expenses/{exp.id}/")
        # Returns 404 because queryset is filtered by user (get_queryset)
        assert resp.status_code == 404
