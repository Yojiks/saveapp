import os
os.environ['DJANGO_SETTINGS_MODULE'] = 'saveapp_project.settings'
import django
django.setup()
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

User = get_user_model()
user = User.objects.create_user(username='tuser_dbg', password='pass123')
client = APIClient()
client.force_authenticate(user=user)

cat_resp = client.post('/api/categories/', {'name': 'Food'}, format='json')
print('cat status', cat_resp.status_code, 'body', cat_resp.content)

expense_data = {'amount': '10.50', 'currency': 'USD', 'date': '2025-11-01', 'category': cat_resp.json().get('id')}
resp = client.post('/api/expenses/', expense_data, format='multipart')
print('expense status', resp.status_code)
try:
    print('expense body', resp.json())
except Exception as e:
    print('expense raw', resp.content)
