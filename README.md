# SaveApp — Приложение для отслеживания расходов

**SaveApp** — это полнофункциональное веб-приложение для управления личными финансами. Приложение позволяет пользователям отслеживать свои расходы по категориям, визуализировать данные в виде диаграмм и анализировать свои траты.

## 🎯 Основной функционал

### 📊 Дашборд
- **Трёхпанельная сводка**: Общая сумма расходов, расходы за текущий месяц, количество транзакций
- **Круговая диаграмма**: Визуализация расходов по категориям (Chart.js)
- **Таблица последних транзакций**: 10 последних записей с датой, категорией, описанием и суммой
- **Цветовая кодировка**: Каждая категория имеет уникальный цвет как в диаграмме, так и в таблице

### 💰 Управление расходами
- **Добавление расходов**: Форма с полями:
  - Сумма (обязательно, положительное число)
  - Валюта (RUB, USD, EUR с выбором по умолчанию RUB)
  - Дата (с кнопками быстрого выбора: Сегодня, Вчера, Позавчера)
  - Категория (выбор из списка)
  - Описание (опционально)
  - Квитанция/чек (загрузка файла)
- **Редактирование и удаление**: Через REST API
- **Фильтрация**: По дате (от/до), категории
- **Поиск**: По описанию

### 🏷️ Управление категориями
- **Создание категорий**: Форма с именем и цветом
- **Редактирование**: Изменение названия и цвета
- **Удаление**: С подтверждением
- **Автоматическое назначение цвета**: Система 7-цветного палитры для консистентности

### 🔐 Аутентификация
- **Регистрация**: Создание нового пользователя с валидацией
- **Вход/Выход**: Session-based и JWT авторизация
- **Защита данных**: Каждый пользователь видит только свои данные (IsOwner permission)
- **Восстановление пароля**: Функция сброса пароля

### 🎨 Дизайн
- **Современный UI**: Минималистичный дизайн с градиентами и тенями
- **Адаптивный макет**: Работает на всех устройствах (мобильные, планшеты, ПК)
- **Анимации**: Плавные переходы, эффекты при наведении, пульсирующие кнопки
- **CSS переменные**: Единая система цветов и стилей

## 🛠️ Технический стек

### Backend
- **Django 5.2.8** — веб-фреймворк
- **Django REST Framework 3.16.1** — API
- **djangorestframework-simplejwt 5.5.1** — JWT аутентификация
- **SQLite** — база данных

### Frontend
- **Django Templates** — шаблонизация
- **Pure CSS 3** — стилизация (12.6 KB, 590+ строк)
- **Chart.js 4** — графики и диаграммы
- **Vanilla JavaScript** — интерактивность

### Тестирование
- **pytest-django 4.11.1** — фреймворк для тестирования
- **66 тестов** с 88% покрытием кода
- Покрытие файлов:
  - models.py: 100%
  - serializers.py: 100%
  - permissions.py: 100%
  - views.py: 91%
  - templates_views.py: 73%

## 📦 Установка и запуск

### Требования
- Python 3.10+
- pip
- virtualenv (опционально, но рекомендуется)

### Быстрый старт

#### 1. Клонирование репозитория
```bash
git clone <repository_url>
cd saveapp
```

#### 2. Создание виртуального окружения
```bash
python -m venv .venv
```

#### 3. Активация виртуального окружения
**На Windows (PowerShell):**
```bash
.venv\Scripts\Activate.ps1
```

**На Windows (CMD):**
```bash
.venv\Scripts\activate.bat
```

**На macOS/Linux:**
```bash
source .venv/bin/activate
```

#### 4. Установка зависимостей
```bash
pip install -r requirements.txt
```

#### 5. Миграция базы данных
```bash
python manage.py migrate
```

#### 6. Создание суперпользователя (опционально)
```bash
python manage.py createsuperuser
```

#### 7. Запуск сервера разработки
```bash
python manage.py runserver
```

Приложение будет доступно по адресу: **http://127.0.0.1:8000/**

## 🌐 Основные страницы

| URL | Описание |
|-----|----------|
| `/` | Дашборд с сводкой и диаграммой расходов |
| `/login/` | Вход в систему |
| `/register/` | Регистрация нового пользователя |
| `/expenses/add/` | Форма добавления расхода |
| `/categories/` | Список категорий |
| `/categories/add/` | Форма добавления категории |
| `/categories/<id>/edit/` | Форма редактирования категории |
| `/password_reset/` | Восстановление пароля |

## 🔌 REST API Endpoints

### Расходы
```
GET    /api/expenses/              - Список всех расходов пользователя
POST   /api/expenses/              - Создание нового расхода
GET    /api/expenses/<id>/         - Получение расхода
PUT    /api/expenses/<id>/         - Обновление расхода
DELETE /api/expenses/<id>/         - Удаление расхода
GET    /api/expenses/summary/      - Сводка расходов (общая и по месяцам)
GET    /api/expenses/by_category/  - Расходы сгруппированные по категориям
```

**Параметры фильтрации для GET /api/expenses/**
```
?date_from=2025-01-01
?date_to=2025-12-31
?category=1
?search=grocery
?ordering=-date (сортировка по дате, убывающий порядок)
```

### Категории
```
GET    /api/categories/     - Список всех категорий пользователя
POST   /api/categories/     - Создание категории
GET    /api/categories/<id>/   - Получение категории
PUT    /api/categories/<id>/   - Обновление категории
DELETE /api/categories/<id>/   - Удаление категории
```

### Аутентификация
```
POST   /api/auth/register/                  - Регистрация
POST   /api/token/                          - Получение JWT токена
POST   /api/token/refresh/                  - Обновление JWT токена
POST   /api/auth/password_reset/            - Запрос на сброс пароля
POST   /api/auth/password_reset_confirm/    - Подтверждение нового пароля
```

## 📝 Примеры API запросов

### Добавление расхода
```bash
curl -X POST http://127.0.0.1:8000/api/expenses/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <jwt_token>" \
  -d '{
    "amount": 1500.50,
    "currency": "RUB",
    "date": "2025-11-15",
    "category": 1,
    "description": "Продукты в магазине",
    "receipt": null
  }'
```

### Получение сводки расходов
```bash
curl http://127.0.0.1:8000/api/expenses/summary/ \
  -H "Authorization: Bearer <jwt_token>"
```

### Получение расходов по категориям
```bash
curl http://127.0.0.1:8000/api/expenses/by_category/ \
  -H "Authorization: Bearer <jwt_token>"
```

### Получение расходов за период
```bash
curl "http://127.0.0.1:8000/api/expenses/?date_from=2025-11-01&date_to=2025-11-30" \
  -H "Authorization: Bearer <jwt_token>"
```

## 🧪 Тестирование

### Запуск всех тестов
```bash
pytest
```

### Запуск тестов с отчётом о покрытии
```bash
pytest --cov=expenses --cov-report=html
```

### Запуск тестов конкретного модуля
```bash
pytest tests/test_models.py
pytest tests/test_views_api.py
pytest tests/test_auth_api.py
```

### Результаты
```
66 passed in 20.62s
Покрытие: 88%
```

## 📂 Структура проекта

```
saveapp/
├── saveapp_project/          # Главные настройки Django
│   ├── settings.py           # Конфигурация
│   ├── urls.py               # Главные маршруты
│   └── wsgi.py
├── expenses/                 # Основное приложение
│   ├── models.py             # Модели (Category, Expense, User)
│   ├── serializers.py        # DRF сериализаторы
│   ├── views.py              # API viewsets
│   ├── permissions.py        # IsOwner permission
│   ├── templates_views.py    # Views для страниц
│   ├── urls.py               # API маршруты
│   ├── frontend_urls.py      # Маршруты страниц
│   ├── migrations/           # Миграции БД
│   ├── templates/expenses/   # HTML шаблоны
│   │   ├── base.html
│   │   ├── dashboard.html
│   │   ├── expense_form.html
│   │   ├── categories_list.html
│   │   ├── category_form.html
│   │   ├── login.html
│   │   ├── register.html
│   │   └── password_reset.html
│   └── apps.py
├── static/                   # Статические файлы
│   ├── css/style.css         # Главный CSS файл (12.6 KB)
│   └── js/auth.js            # JavaScript аутентификации
├── tests/                    # Тесты
│   ├── test_models.py
│   ├── test_serializers.py
│   ├── test_views_api.py
│   ├── test_auth_api.py
│   └── conftest.py
├── manage.py
├── db.sqlite3                # База данных
├── requirements.txt          # Зависимости
├── pytest.ini               # Конфиг pytest
└── README.md                # Этот файл
```

## 🎨 CSS Особенности

### Система цветов (CSS переменные)
```css
--primary: #2563eb          /* Синий */
--secondary: #8b5cf6        /* Фиолетовый */
--success: #10b981          /* Зелёный */
--warning: #f59e0b          /* Оранжевый */
--danger: #ef4444           /* Красный */
--gray-50 до --gray-950     /* Шкала серого */
```

### Анимации
- **fadeIn**: Появление элемента (0.5s)
- **slideUp**: Скольжение вверх (0.6s)
- **slideDown**: Скольжение вниз (0.3s)
- **pulse**: Пульсирующий эффект (2s)
- **spin**: Вращение (1s)
- **bounce**: Прыгающий эффект (1s)

### Адаптивность
- **Desktop**: Полная функциональность, сетка 3 колонки
- **Tablet (768px)**: Сетка 2 колонки
- **Mobile (480px)**: Сетка 1 колонка

## 🔒 Безопасность

- **CSRF Protection**: Встроенная защита Django от CSRF атак
- **Password Hashing**: Использование bcrypt для хеширования паролей
- **User Isolation**: Каждый пользователь видит только свои данные
- **SQL Injection Protection**: ORM защита от инъекций
- **CORS**: Настроено для безопасной работы с фронтенд-приложениями
- **JWT Tokens**: Для API безопасная передача учётных данных

## 🚀 Развёртывание

### На собственном сервере
1. Используйте Gunicorn вместо встроенного сервера:
   ```bash
   pip install gunicorn
   gunicorn saveapp_project.wsgi:application
   ```

2. Используйте Nginx как reverse proxy

3. Установите SSL сертификат (Let's Encrypt)

4. Настройте базу данных (PostgreSQL рекомендуется для продакшена)

## 📄 Модели данных

### User
Встроенная модель Django с полями:
- `username` — уникальное имя пользователя
- `email` — email
- `password` — зашифрованный пароль

### Category
```python
class Category(models.Model):
    user = ForeignKey(User)           # Владелец категории
    name = CharField(max_length=50)   # Название
    color = CharField(max_length=7)   # HEX цвет
    parent = ForeignKey(Category)     # Родительская категория (опционально)
    created_at = DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('user', 'name')  # Имя уникально для каждого пользователя
```

### Expense
```python
class Expense(models.Model):
    user = ForeignKey(User)                # Владелец расхода
    category = ForeignKey(Category)        # Категория
    amount = DecimalField(max_digits=10, decimal_places=2)  # Сумма (>0)
    currency = CharField(max_length=3)     # Код валюты (RUB/USD/EUR)
    date = DateField()                     # Дата расхода
    description = TextField()              # Описание
    receipt = FileField(upload_to='receipts/')  # Чек/квитанция
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)
    
    class Meta:
        indexes = [
            Index(fields=['user', 'date']),
            Index(fields=['category', 'date']),
        ]
        ordering = ['-date']
```

## 🐛 Известные проблемы и ограничения

- Приложение использует SQLite, не рекомендуется для использования более чем 100 одновременных пользователей
- Файлы квитанций сохраняются в файловой системе (используйте S3 для продакшена)
- Восстановление пароля требует настройки email сервера

## 📞 Техническая поддержка

Если у вас возникли проблемы:

1. Проверьте логи: `python manage.py runserver` выведет ошибки
2. Проверьте миграции: `python manage.py migrate`
3. Очистите кэш браузера (Ctrl+Shift+Delete)
4. Перезагрузите сервер разработки

## 📖 Дополнительные ресурсы

- [Django документация](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [Chart.js документация](https://www.chartjs.org/)

## 📜 Лицензия

MIT License — свободно используйте для личных проектов.

---

**Версия:** 1.0.0  
**Дата создания:** Ноябрь 2025  
**Статус:** ✅ Production Ready