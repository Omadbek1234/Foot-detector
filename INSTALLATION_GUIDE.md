# Installation & Setup Guide

## Prerequisites

- Python 3.9 or higher
- pip (Python package manager)
- Virtual environment tool (venv or virtualenv)
- Git

## Step-by-Step Installation

### 1. Clone or Download the Project

```bash
cd /path/to/project
```

### 2. Create Virtual Environment

```bash
# Linux/MacOS
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Environment Configuration

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit `.env` with your API keys:

```env
# OpenAI Vision API (for food image recognition)
OPENAI_API_KEY=sk-your-key-here

# USDA FoodData Central API (for nutrition data)
USDA_API_KEY=your-usda-key-here

# Groq API (for ingredient analysis - free)
GROQ_API_KEY=your-groq-key-here

# Optional: Bing Image Search
BING_SEARCH_API_KEY=your-bing-key-here

# Database Settings (optional, leave as is for SQLite)
DATABASE_URL=sqlite:///db.sqlite3

# Django Security
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Email Configuration (optional)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-password
```

### 5. Database Initialization

```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create logs directory (needed for logging)
mkdir -p logs
```

### 6. Populate Initial Data

```bash
# Add Uzbek dishes and common foods
python manage.py populate_foods
```

### 7. Create Superuser (Admin Account)

```bash
python manage.py createsuperuser
```

Enter your desired username, email, and password.

### 8. Run Development Server

```bash
python manage.py runserver
```

Access the application:
- **Homepage**: http://localhost:8000/
- **Admin Panel**: http://localhost:8000/admin/
- **API Documentation**: http://localhost:8000/api/docs/
- **ReDoc**: http://localhost:8000/api/redoc/

---

## API Keys Setup

### OpenAI Vision API

1. Sign up at https://platform.openai.com
2. Get your API key from https://platform.openai.com/api-keys
3. Add to `.env`: `OPENAI_API_KEY=sk-...`

### USDA FoodData Central API

1. Register at https://fdc.nal.usda.gov/api-key
2. Get your API key (free access available)
3. Add to `.env`: `USDA_API_KEY=...`

### Groq API (Free Alternative)

1. Sign up at https://console.groq.com
2. Get your API key
3. Add to `.env`: `GROQ_API_KEY=...`

---

## First Steps

### 1. Access Admin Dashboard

```
URL: http://localhost:8000/admin/
Username: (your superuser username)
Password: (your superuser password)
```

### 2. Add Foods (Optional)

In the admin dashboard:
- Click "Foods" 
- Click "Add Food"
- Fill in food details (name, calories, nutrition, etc.)
- Save

Or use the populate command (already done):
```bash
python manage.py populate_foods
```

### 3. Create User Profile

```bash
curl -X POST http://localhost:8000/api/v1/profiles/create_or_update/ \
  -H "Authorization: Token YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "weight": 75,
    "height": 175,
    "age": 30,
    "gender": "M",
    "goal": "lose",
    "activity_level": "moderate"
  }'
```

### 4. Generate Meal Plan

```bash
curl -X POST http://localhost:8000/api/v1/meal-plans/generate_daily/ \
  -H "Authorization: Token YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "include_uzbek_dishes": true
  }'
```

### 5. Test Food Recognition

```bash
curl -X POST http://localhost:8000/api/v1/recognition/recognize/ \
  -H "Authorization: Token YOUR_TOKEN" \
  -F "image=@your_food_image.jpg" \
  -F "portion_grams=150"
```

---

## Production Deployment

### Database Migration to PostgreSQL

For production, use PostgreSQL instead of SQLite:

```bash
# Install PostgreSQL adapter
pip install psycopg2-binary

# Update .env
DATABASE_URL=postgresql://user:password@localhost:5432/food_manager

# Run migrations
python manage.py migrate
```

### Static Files Collection

```bash
python manage.py collectstatic --noinput
```

### Environment Variables for Production

```env
DEBUG=False
SECRET_KEY=your-very-long-random-secret-key
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
CSRF_TRUSTED_ORIGINS=https://yourdomain.com

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/food_manager

# Email
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

### Using Gunicorn

```bash
# Install gunicorn
pip install gunicorn

# Run
gunicorn food_manager.wsgi:application --bind 0.0.0.0:8000
```

### Using Docker

Create `Dockerfile`:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

RUN python manage.py collectstatic --noinput
RUN python manage.py migrate

EXPOSE 8000

CMD ["gunicorn", "food_manager.wsgi:application", "--bind", "0.0.0.0:8000"]
```

Build and run:
```bash
docker build -t food-manager .
docker run -p 8000:8000 food-manager
```

---

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'rest_framework'"

**Solution:**
```bash
pip install djangorestframework
```

### Issue: "CommandError: App registry isn't populated yet"

**Solution:**
```bash
# Make sure you're not running python in the project directory
cd /path/to/project
python manage.py migrate
```

### Issue: "Permission denied" when creating logs

**Solution:**
```bash
mkdir -p logs
chmod 755 logs
```

### Issue: "No module named 'ultralytics'" (YOLOv8)

**Solution:**
```bash
pip install ultralytics
```

### Issue: "ConnectionRefusedError" with API services

**Solution:**
- Verify API keys in `.env`
- Check internet connection
- Verify API services are accessible

---

## Testing

### Run Tests

```bash
python manage.py test foods
```

### Test with provided test data

Visit the API documentation:
```
http://localhost:8000/api/docs/
```

Try endpoints directly in the Swagger UI.

---

## Development Tips

### Enable Debug Toolbar

```bash
pip install django-debug-toolbar
```

Add to `INSTALLED_APPS` in settings.py:
```python
INSTALLED_APPS = [
    ...
    'debug_toolbar',
]
```

### Create Test Data

```python
python manage.py shell

from foods.models import Food, UserProfile
from django.contrib.auth.models import User

# Create a test food
food = Food.objects.create(
    name="Test Food",
    calories=200,
    protein=20,
    fat=10,
    carbohydrates=25
)

# Create a test user with profile
user = User.objects.create_user(username='testuser', password='testpass123')
profile = UserProfile.objects.create(
    user=user,
    weight=75,
    height=175,
    age=30,
    gender='M'
)
```

---

## Common Management Commands

```bash
# Create superuser
python manage.py createsuperuser

# populate foods database
python manage.py populate_foods

# Make migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Run development server
python manage.py runserver

# Open Python shell
python manage.py shell

# Create app
python manage.py startapp app_name

# Check for issues
python manage.py check

# Export data
python manage.py dumpdata > data.json

# Import data
python manage.py loaddata data.json

# Clear cache
python manage.py clear_cache
```

---

## Next Steps

1. **Customize the System:**
   - Add more foods to database
   - Customize meal planning algorithm
   - Add more recipe variations

2. **Integration:**
   - Integrate with frontend application
   - Setup mobile app
   - Add third-party services

3. **Enhancement:**
   - Train custom YOLOv8 model on food dataset
   - Add machine learning recommendations
   - Implement progress analytics

4. **Deployment:**
   - Configure production server
   - Setup SSL/TLS certificates
   - Configure DNS and domain

---

## Support & Resources

- Django Documentation: https://docs.djangoproject.com/
- Django REST Framework: https://www.django-rest-framework.org/
- drf-spectacular: https://drf-spectacular.readthedocs.io/
- Swagger/OpenAPI: https://swagger.io/
- YOLOv8: https://github.com/ultralytics/ultralytics

---

**Version:** 1.0.0  
**Last Updated:** March 25, 2024
