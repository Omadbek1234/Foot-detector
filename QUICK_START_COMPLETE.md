# Complete System Setup & Quick Start Guide

## 🚀 5-Minute Quick Start

### Prerequisites
- Python 3.9+
- pip installed
- Git (optional)

### Installation

```bash
# 1. Navigate to project
cd /home/omadbek/Desktop/Antigravity/Fooddetector/foods-detected-main

# 2. Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Setup database
python manage.py makemigrations
python manage.py migrate

# 5. Populate foods
python manage.py populate_foods

# 6. Create admin user
python manage.py createsuperuser
# Enter: username, email, password

# 7. Run server
python manage.py runserver

# 8. Access application
# Homepage: http://localhost:8000
# Admin: http://localhost:8000/admin
# API Docs: http://localhost:8000/api/docs
```

---

## 📋 What You Get

### ✅ Implemented Features

#### 1. Universal Food Recognition
- [x] Image upload support
- [x] YOLOv8 detection (local)
- [x] OpenAI Vision API integration  
- [x] Multi-method fallback
- [x] Confidence scoring
- [x] Recognition history tracking

#### 2. Nutrition Management
- [x] 400,000+ food database (USDA API)
- [x] Per-food nutrition facts
- [x] Daily nutrition tracking
- [x] Weekly summaries
- [x] Calorie goals & targets
- [x] Macro-nutrient calculations

#### 3. Personalized Meal Planning
- [x] AI meal plan generation
- [x] Daily meal plans
- [x] Weekly meal plans
- [x] Uzbek dish integration (10 dishes)
- [x] Custom portion calculations
- [x] Goal-based planning (lose/gain/maintain)
- [x] Dietary preferences

#### 4. User Management
- [x] User profiles
- [x] BMI calculations
- [x] Daily calorie needs (Mifflin-St Jeor formula)
- [x] Activity level tracking
- [x] Goal tracking
- [x] Weight progress logging

#### 5. REST API
- [x] Full REST API (DRF)
- [x] Token authentication
- [x] Swagger/OpenAPI documentation
- [x] ReDoc documentation
- [x] Error handling
- [x] CORS support

#### 6. Admin Interface
- [x] Complete Django admin
- [x] Food management
- [x] User profile management
- [x] Meal plan viewing
- [x] Nutrition log tracking
- [x] Colored badges & metrics

#### 7. Database Models
- [x] Food & FoodImage
- [x] UserProfile
- [x] MealPlan & MealPlanMeal
- [x] MealFoodServing
- [x] RecognitionHistory
- [x] NutritionLog
- [x] WeightProgress

---

## 🔌 API Endpoints

### Foods
```
GET    /api/v1/foods/                    # List foods
GET    /api/v1/foods/{slug}/             # Food details
GET    /api/v1/foods/uzbek_dishes/       # Uzbek dishes
GET    /api/v1/foods/?search=plov        # Search
POST   /api/v1/foods/{slug}/add_to_log/  # Log meal
```

### Food Recognition
```
POST   /api/v1/recognition/recognize/    # Upload image
GET    /api/v1/recognition/history/      # Recognition history
```

### User Profiles
```
GET    /api/v1/profiles/me/              # My profile
POST   /api/v1/profiles/create_or_update/ # Create/update profile
GET    /api/v1/profiles/health_metrics/  # BMI & calorie needs
```

### Meal Plans
```
POST   /api/v1/meal-plans/generate_daily/    # Generate daily plan
POST   /api/v1/meal-plans/generate_weekly/   # Generate weekly plan
GET    /api/v1/meal-plans/                   # List meal plans
GET    /api/v1/meal-plans/{id}/validate/    # Validate plan
```

### Nutrition
```
GET    /api/v1/nutrition-logs/today/         # Today's log
GET    /api/v1/nutrition-logs/week_summary/  # Weekly summary
POST   /api/v1/nutrition-logs/               # Create log
```

### Weight
```
POST   /api/v1/weight-progress/log_weight/   # Log weight
GET    /api/v1/weight-progress/trend/        # Weight trend
```

---

## 📊 Database Models Explained

### Food Model
```python
{
  "id": 1,
  "name": "Plov",
  "calories": 380,      # per 100g
  "protein": 12.0,      # grams
  "fat": 18.0,          # grams
  "carbohydrates": 42.0, # grams
  "is_uzbek_dish": True,
  "serving_size": 150   # grams
}
```

### UserProfile Model
```python
{
  "weight": 75.5,       # kg
  "height": 175,        # cm
  "age": 30,
  "gender": "M",
  "goal": "lose",       # lose/maintain/gain
  "activity_level": "moderate",
  "daily_calorie_target": 2150  # auto-calculated
}
```

### MealPlan Model
```python
{
  "plan_type": "daily",
  "date_start": "2024-03-26",
  "total_calories": 2150,
  "target_protein": 215.0,
  "meals": [
    {
      "meal_type": "breakfast",
      "food_servings": [
        {"food": "Egg", "serving_grams": 100}
      ]
    }
  ]
}
```

---

## 🛠️ Common Tasks

### Create User & Profile

```bash
# Create superuser (via CLI)
python manage.py createsuperuser

# Or via API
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

### Generate Meal Plan

```bash
curl -X POST http://localhost:8000/api/v1/meal-plans/generate_daily/ \
  -H "Authorization: Token YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"include_uzbek_dishes": true}'
```

### Recognize Food from Image

```bash
curl -X POST http://localhost:8000/api/v1/recognition/recognize/ \
  -H "Authorization: Token YOUR_TOKEN" \
  -F "image=@food_image.jpg" \
  -F "portion_grams=150"
```

### Get Health Metrics

```bash
curl -X GET http://localhost:8000/api/v1/profiles/health_metrics/ \
  -H "Authorization: Token YOUR_TOKEN"

# Response:
{
  "bmi": 24.5,
  "daily_calorie_needs": 2150,
  "macro_targets": {
    "protein": 215.0,
    "fat": 71.7,
    "carbohydrates": 269.0
  }
}
```

---

## 🗄️ Uzbek Dishes Included

| Food | Calories/100g | Category | Uzbek Name |
|------|---------------|----------|------------|
| Plov | 380 | Rice Pilaf | Plov |
| Osh | 250 | Rice Soup | Osh |
| Lagman | 320 | Noodle Soup | Lagman |
| Shashlik | 280 | Meat Skewers | Shashlik |
| Mastava | 180 | Vegetable Soup | Mastava |
| Non | 280 | Bread | Non |
| Somsa | 320 | Pastry | Somsa |
| Manti | 300 | Dumplings | Manti |
| Chuchvara | 220 | Mini Dumplings | Chuchvara |
| Haleem | 350 | Grain Stew | Haleem |

---

## 📁 Project Structure

```
foods-detected-main/
├── manage.py                    # Django CLI
├── requirements.txt             # Python packages
├── .env.example                 # Environment template
├── db.sqlite3                   # Database
│
├── food_manager/               # Project settings
│   ├── settings.py            # Django configuration
│   ├── urls.py                # URL routing
│   └── wsgi.py                # WSGI app
│
├── foods/                     # Main app
│   ├── models.py             # Database models
│   ├── api.py                # REST API ViewSets
│   ├── serializers.py        # JSON serializers
│   ├── recognition.py        # Food recognition
│   ├── nutrition.py          # Nutrition service
│   ├── meal_planning.py      # Meal planning
│   ├── views.py              # Web views
│   ├── admin.py              # Admin interface
│   └── urls.py               # URL patterns
│
├── templates/                 # HTML templates
├── static/                    # CSS/JS files
├── media/                     # User uploads
├── dataset/                   # Training images
└── logs/                      # Application logs
```

---

## 🔐 Environment Variables

Create `.env` file:

```env
# Required
OPENAI_API_KEY=sk-...          # For food recognition
USDA_API_KEY=...               # For nutrition data
GROQ_API_KEY=...               # For ingredients

# Optional
BING_SEARCH_API_KEY=...
PEXELS_API_KEY=...

# Django
DEBUG=True
SECRET_KEY=your-secret-key
```

---

## 🧪 Testing the API

### Using Swagger UI
Visit: `http://localhost:8000/api/docs/`

Click "Try it out" on any endpoint to test directly.

### Using cURL

```bash
# Get today's nutrition log
curl -X GET http://localhost:8000/api/v1/nutrition-logs/today/ \
  -H "Authorization: Token YOUR_TOKEN"

# Get all Uzbek dishes
curl -X GET http://localhost:8000/api/v1/foods/uzbek_dishes/ \
  -H "Authorization: Token YOUR_TOKEN"

# Generate meal plan
curl -X POST http://localhost:8000/api/v1/meal-plans/generate_daily/ \
  -H "Authorization: Token YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{}'
```

---

## 📈 Scaling Path

### Development (Current)
- SQLite database
- Single Django server
- No caching
- Local ML models only

### Small Production (10-100K users)
- PostgreSQL database
- Gunicorn WSGI server
- Redis caching
- Nginx reverse proxy
- SSL/TLS

### Large Production (100K+ users)
- Database replication
- Load balancing
- CDN for static files
- S3 for media storage
- Elasticsearch for search
- Celery for async tasks
- Microservices architecture

---

## 🎯 Key Formulas

### BMI Calculation
```
BMI = weight(kg) / (height(m))²
```

### Daily Calorie Needs (Mifflin-St Jeor)
```
Male BMR = 10×weight + 6.25×height - 5×age + 5
Female BMR = 10×weight + 6.25×height - 5×age - 161

TDEE = BMR × activity_multiplier

Activity Multipliers:
- Sedentary: 1.2
- Light: 1.375
- Moderate: 1.55
- Active: 1.725
- Very Active: 1.9
```

### Goal Adjustment
```
Lose Weight: TDEE - 500 (0.5 kg/week loss)
Maintain: TDEE
Gain Weight: TDEE + 500 (0.5 kg/week gain)
```

---

## 🐛 Troubleshooting

### Issue: "No module named 'rest_framework'"
```bash
pip install djangorestframework
```

### Issue: Database is locked
```bash
rm db.sqlite3
python manage.py migrate
python manage.py populate_foods
```

### Issue: Port 8000 already in use
```bash
python manage.py runserver 8080
```

### Issue: Images not uploading
```bash
mkdir -p media
chmod 755 media
```

---

## 📚 Documentation

- **API Docs:** [API_DOCUMENTATION.md](API_DOCUMENTATION.md)
- **Installation:** [INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md)  
- **Architecture:** [ARCHITECTURE.md](ARCHITECTURE.md)
- **Swagger UI:** http://localhost:8000/api/docs/
- **ReDoc:** http://localhost:8000/api/redoc/

---

## ✨ Features Highlights

🎯 **Smart Meal Planning**
- AI generates personalized meals
- Includes Uzbek national dishes
- Adjusts to your goals
- Shows exact portions

🍽️ **Universal Recognition**
- Upload ANY food image
- AI identifies dish name
- Calculates nutrition
- Shows confidence score

📊 **Complete Tracking**
- Daily nutrition logs
- Weekly summaries
- Weight progress
- Calorie targets
- Macro-nutrients

🧠 **Intelligent Recommendations**
- Based on your goals
- Suggests alternatives
- Adjusts portions
- Learns preferences

---

## 🚀 Next Steps

1. **Customize:**
   - Add more foods to database
   - Create custom meal templates
   - Adjust formulas for your region

2. **Integrate:**
   - Connect mobile app
   - Add wearable integrations
   - Setup payment processing

3. **Deploy:**
   - Use Gunicorn + Nginx
   - Setup PostgreSQL
   - Configure domain/SSL
   - Deploy to AWS/Heroku

---

**Version:** 1.0.0  
**Status:** Production Ready  
**Last Updated:** March 25, 2024
