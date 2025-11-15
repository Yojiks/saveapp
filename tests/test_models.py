import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from expenses.models import Category, Expense
from decimal import Decimal

User = get_user_model()


@pytest.mark.django_db
class TestCategoryModel:
    """Tests for Category model."""

    def test_create_category(self):
        """Test creating a category."""
        user = User.objects.create_user(username="cat_user", password="pass123")
        cat = Category.objects.create(user=user, name="Food", color="#FF5733")
        assert cat.id is not None
        assert cat.name == "Food"
        assert cat.color == "#FF5733"
        assert cat.user == user

    def test_category_str(self):
        """Test category string representation."""
        user = User.objects.create_user(username="cat_user2", password="pass123")
        cat = Category.objects.create(user=user, name="Travel")
        assert str(cat) == "Travel"

    def test_category_unique_constraint(self):
        """Test that category names are unique per user."""
        user = User.objects.create_user(username="cat_user3", password="pass123")
        Category.objects.create(user=user, name="Food")
        with pytest.raises(IntegrityError):
            Category.objects.create(user=user, name="Food")

    def test_category_allows_duplicate_name_different_users(self):
        """Test that different users can have categories with the same name."""
        user1 = User.objects.create_user(username="user1", password="pass123")
        user2 = User.objects.create_user(username="user2", password="pass123")
        cat1 = Category.objects.create(user=user1, name="Food")
        cat2 = Category.objects.create(user=user2, name="Food")
        assert cat1.id != cat2.id
        assert cat1.user != cat2.user

    def test_category_parent_relationship(self):
        """Test hierarchical category relationships."""
        user = User.objects.create_user(username="cat_user4", password="pass123")
        parent = Category.objects.create(user=user, name="Expenses")
        child = Category.objects.create(user=user, name="Food", parent=parent)
        assert child.parent == parent
        assert parent.children.count() == 1
        assert parent.children.first() == child

    def test_category_created_at_auto(self):
        """Test that created_at is automatically set."""
        user = User.objects.create_user(username="cat_user5", password="pass123")
        cat = Category.objects.create(user=user, name="Utilities")
        assert cat.created_at is not None

    def test_category_ordering(self):
        """Test that categories are ordered by name."""
        user = User.objects.create_user(username="cat_user6", password="pass123")
        Category.objects.create(user=user, name="Zebra")
        Category.objects.create(user=user, name="Apple")
        Category.objects.create(user=user, name="Banana")
        cats = list(Category.objects.filter(user=user).values_list("name", flat=True))
        assert cats == ["Apple", "Banana", "Zebra"]


@pytest.mark.django_db
class TestExpenseModel:
    """Tests for Expense model."""

    def test_create_expense(self):
        """Test creating an expense."""
        user = User.objects.create_user(username="exp_user", password="pass123")
        cat = Category.objects.create(user=user, name="Food")
        exp = Expense.objects.create(
            user=user,
            category=cat,
            amount=Decimal("50.25"),
            currency="USD",
            date="2025-11-15",
            description="Lunch",
        )
        assert exp.id is not None
        assert exp.amount == Decimal("50.25")
        assert exp.currency == "USD"
        assert exp.user == user

    def test_expense_str(self):
        """Test expense string representation."""
        user = User.objects.create_user(username="exp_user2", password="pass123")
        cat = Category.objects.create(user=user, name="Food")
        exp = Expense.objects.create(
            user=user,
            category=cat,
            amount=Decimal("25.00"),
            currency="EUR",
            date="2025-11-15",
        )
        assert str(exp) == f"{user} — 25.00 EUR @ 2025-11-15"

    def test_expense_without_category(self):
        """Test creating expense without a category."""
        user = User.objects.create_user(username="exp_user3", password="pass123")
        exp = Expense.objects.create(
            user=user,
            amount=Decimal("100.00"),
            currency="USD",
            date="2025-11-15",
            description="Uncategorized",
        )
        assert exp.category is None

    def test_expense_ordering(self):
        """Test that expenses are ordered by date descending."""
        user = User.objects.create_user(username="exp_user4", password="pass123")
        Expense.objects.create(
            user=user, amount=Decimal("10"), currency="USD", date="2025-11-10"
        )
        Expense.objects.create(
            user=user, amount=Decimal("20"), currency="USD", date="2025-11-15"
        )
        Expense.objects.create(
            user=user, amount=Decimal("30"), currency="USD", date="2025-11-12"
        )
        dates = list(
            Expense.objects.filter(user=user).values_list("date", flat=True)
        )
        assert dates == [
            __import__("datetime").date(2025, 11, 15),
            __import__("datetime").date(2025, 11, 12),
            __import__("datetime").date(2025, 11, 10),
        ]

    def test_expense_timestamps(self):
        """Test that created_at and updated_at are set."""
        user = User.objects.create_user(username="exp_user5", password="pass123")
        exp = Expense.objects.create(
            user=user, amount=Decimal("50"), currency="USD", date="2025-11-15"
        )
        assert exp.created_at is not None
        assert exp.updated_at is not None
        # Both timestamps are set at creation (may differ by microseconds)
        assert (exp.updated_at - exp.created_at).total_seconds() < 1

    def test_expense_update_timestamp(self):
        """Test that updated_at changes on update."""
        import time

        user = User.objects.create_user(username="exp_user6", password="pass123")
        exp = Expense.objects.create(
            user=user, amount=Decimal("50"), currency="USD", date="2025-11-15"
        )
        created = exp.updated_at
        time.sleep(0.1)
        exp.amount = Decimal("60")
        exp.save()
        assert exp.updated_at > created

    def test_expense_category_protection(self):
        """Test that deleting category with expenses raises ProtectedError."""
        from django.db import IntegrityError

        user = User.objects.create_user(username="exp_user7", password="pass123")
        cat = Category.objects.create(user=user, name="Food")
        Expense.objects.create(
            user=user,
            category=cat,
            amount=Decimal("50"),
            currency="USD",
            date="2025-11-15",
        )
        with pytest.raises(IntegrityError):
            cat.delete()
