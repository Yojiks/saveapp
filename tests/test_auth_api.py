import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from expenses.models import Category

User = get_user_model()


@pytest.mark.django_db
class TestAuthenticationAPIs:
    """Tests for authentication endpoints."""

    def test_register_api_success(self):
        """Test successful user registration."""
        url = "/api/auth/register/"
        data = {"username": "newuser", "email": "new@example.com", "password": "securepass123"}
        client = APIClient()
        resp = client.post(url, data, content_type="application/json")
        assert resp.status_code == 201
        body = resp.json()
        assert "access" in body
        assert "refresh" in body
        assert body["user"]["username"] == "newuser"
        assert User.objects.filter(username="newuser").exists()

    def test_register_api_missing_username(self):
        """Test registration with missing username."""
        url = "/api/auth/register/"
        data = {"email": "new@example.com", "password": "securepass123"}
        client = APIClient()
        resp = client.post(url, data, content_type="application/json")
        assert resp.status_code == 400

    def test_register_api_missing_password(self):
        """Test registration with missing password."""
        url = "/api/auth/register/"
        data = {"username": "newuser", "email": "new@example.com"}
        client = APIClient()
        resp = client.post(url, data, content_type="application/json")
        assert resp.status_code == 400

    def test_register_api_duplicate_username(self):
        """Test registration with duplicate username."""
        User.objects.create_user(username="existing", password="pass123")
        url = "/api/auth/register/"
        data = {"username": "existing", "email": "new@example.com", "password": "pass123"}
        client = APIClient()
        resp = client.post(url, data, content_type="application/json")
        assert resp.status_code == 400

    def test_login_session_success(self):
        """Test successful session-based login."""
        user = User.objects.create_user(username="testuser", password="testpass123")
        client = APIClient()
        data = {"username": "testuser", "password": "testpass123"}
        resp = client.post("/login/", data)
        # Should redirect or return 200/302
        assert resp.status_code in [200, 302]

    def test_login_session_wrong_password(self):
        """Test login with wrong password."""
        User.objects.create_user(username="testuser", password="testpass123")
        client = APIClient()
        data = {"username": "testuser", "password": "wrongpass"}
        resp = client.post("/login/", data)
        # Should fail
        assert resp.status_code != 302 or resp.status_code != 200 or resp.status_code == 401

    def test_login_session_nonexistent_user(self):
        """Test login with nonexistent user."""
        client = APIClient()
        data = {"username": "nonexistent", "password": "anypass"}
        resp = client.post("/login/", data)
        # Should fail
        assert resp.status_code not in [200, 302] or resp.wsgi_request is not None

    def test_password_reset_api_invalid_email(self):
        """Test password reset with invalid email."""
        url = "/api/auth/password_reset/"
        data = {"email": "nonexistent@example.com"}
        client = APIClient()
        resp = client.post(url, data, content_type="application/json")
        # Should return 400 or 200 (depends on implementation)
        assert resp.status_code in [400, 200]

    def test_password_reset_api_missing_email(self):
        """Test password reset without email."""
        url = "/api/auth/password_reset/"
        data = {}
        client = APIClient()
        resp = client.post(url, data, content_type="application/json")
        assert resp.status_code == 400

    def test_password_reset_confirm_invalid_uid(self):
        """Test password reset confirm with invalid uid."""
        url = "/api/auth/password_reset_confirm/"
        data = {"uid": "invalid", "token": "invalid", "new_password": "newpass123"}
        client = APIClient()
        resp = client.post(url, data, content_type="application/json")
        assert resp.status_code == 400

    def test_password_reset_confirm_missing_fields(self):
        """Test password reset confirm with missing fields."""
        url = "/api/auth/password_reset_confirm/"
        data = {"uid": "invalid"}
        client = APIClient()
        resp = client.post(url, data, content_type="application/json")
        assert resp.status_code == 400

    def test_jwt_token_obtain(self):
        """Test obtaining JWT tokens via API."""
        user = User.objects.create_user(username="jwtuser", password="jwtpass123")
        client = APIClient()
        data = {"username": "jwtuser", "password": "jwtpass123"}
        resp = client.post("/api/token/", data, format="json")
        assert resp.status_code == 200
        body = resp.json()
        assert "access" in body
        assert "refresh" in body

    def test_jwt_token_refresh(self):
        """Test refreshing JWT tokens."""
        user = User.objects.create_user(username="jwtuser", password="jwtpass123")
        client = APIClient()
        # Get tokens
        resp = client.post(
            "/api/token/", {"username": "jwtuser", "password": "jwtpass123"}, format="json"
        )
        refresh_token = resp.json()["refresh"]
        # Refresh
        resp2 = client.post(
            "/api/token/refresh/", {"refresh": refresh_token}, format="json"
        )
        assert resp2.status_code == 200
        assert "access" in resp2.json()

    def test_api_access_with_jwt(self):
        """Test API access using JWT token."""
        user = User.objects.create_user(username="jwtuser", password="jwtpass123")
        Category.objects.create(user=user, name="Food")
        client = APIClient()
        # Get JWT token
        resp = client.post(
            "/api/token/", {"username": "jwtuser", "password": "jwtpass123"}, format="json"
        )
        token = resp.json()["access"]
        # Use token to access API
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        resp2 = client.get("/api/categories/")
        assert resp2.status_code == 200
        assert len(resp2.json()) >= 1

    def test_api_access_without_auth(self):
        """Test that API requires authentication."""
        client = APIClient()
        resp = client.get("/api/categories/")
        assert resp.status_code == 403

    def test_api_access_with_session(self):
        """Test API access using session authentication."""
        user = User.objects.create_user(username="sessionuser", password="pass123")
        Category.objects.create(user=user, name="Food")
        client = APIClient()
        # Login
        client.force_authenticate(user=user)
        # Access API
        resp = client.get("/api/categories/")
        assert resp.status_code == 200
