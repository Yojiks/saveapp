import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_create_expense_and_report():
    User = get_user_model()
    user = User.objects.create_user(username="tuser", password="pass123")
    client = APIClient()
    client.force_authenticate(user=user)

    # create category
    cat_resp = client.post('/api/categories/', {'name': 'Food'}, format='json')
    assert cat_resp.status_code == 201
    cat_id = cat_resp.json()['id']

    # create expenses
    resp = client.post('/api/expenses/', {'amount': '10.50', 'currency': 'USD', 'date': '2025-11-01', 'category': cat_id}, format='multipart')
    assert resp.status_code == 201

    # report by_category
    rep = client.get('/api/expenses/by_category/')
    assert rep.status_code == 200
    data = rep.json()
    assert any(d.get('category__name') == 'Food' for d in data)

    # summary
    sumr = client.get('/api/expenses/summary/')
    assert sumr.status_code == 200
    assert float(sumr.json().get('total', 0)) >= 10
