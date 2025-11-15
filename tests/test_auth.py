import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model


@pytest.mark.django_db
def test_register_api(client):
    url = "/api/auth/register/"
    data = {"username": "u1", "email": "u1@example.com", "password": "secret123"}
    resp = client.post(url, data, content_type="application/json")
    assert resp.status_code == 201
    body = resp.json()
    assert "access" in body and "refresh" in body
    User = get_user_model()
    assert User.objects.filter(username="u1").exists()
