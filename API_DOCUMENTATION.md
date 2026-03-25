# 🥗 Food Recognition & Nutrition API Documentation

## Overview

Complete REST API for food recognition, nutrition analysis, and personalized meal planning system with support for Uzbek national dishes.

**Base URL:** `http://localhost:8000/api/v1/`

**API Documentation (Swagger UI):** `http://localhost:8000/api/docs/`

---

## Quick Start

### 1. Get Authentication Token

```bash
curl -X POST http://localhost:8000/api/v1/user-token/ \
  -H "Content-Type: application/json" \
  -d "{\"username\": \"your_username\", \"password\": \"your_password\"}"
```

**Response:**
```json
{
  "token": "9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b"
}
```

Use this token in all subsequent requests:
```bash
Authorization: Token YOUR_TOKEN_HERE
```

---

## Core Endpoints

### 🍽️ FOODS

#### List All Foods
```http
GET /api/v1/foods/
```

**Query Parameters:**
- `search`: Search by name or description
- `category`: Filter by category (meat, vegetable, fruit, dairy, grain, uzbek_dish, etc.)
- `ordering`: Sort by field (created_at, name, calories)

**Example:**
```bash
curl -X GET 'http://localhost:8000/api/v1/foods/?search=plov&ordering=-calories' \
  -H "Authorization: Token YOUR_TOKEN"
```

**Response:**
```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "name": "Plov",
      "slug": "plov",
      "description": "Traditional Uzbek rice pilaf with meat, carrots, and spices",
      "calories": 380,
      "protein": 12.0,
      "fat": 18.0,
      "carbohydrates": 42.0,
      "fiber": 2.0,
      "sugar": 1.0,
      "category": "uzbek_dish",
      "serving_size": 150,
      "is_uzbek_dish": true,
      "uzbek_name": "Plov",
      "images": [],
      "image_count": 0,
      "nutrition_per_serving": {
        "calories": 570,
        "protein": 18.0,
        "fat": 27.0,
        "carbohydrates": 63.0,
        "fiber": 3.0,
        "sugar": 1.5
      },
      "created_at": "2024-03-25T10:30:00Z",
      "updated_at": "2024-03-25T10:30:00Z"
    }
  ]
}
```

#### Get Food Details
```http
GET /api/v1/foods/{slug}/
```

**Example:**
```bash
curl -X GET 'http://localhost:8000/api/v1/foods/plov/' \
  -H "Authorization: Token YOUR_TOKEN"
```

#### Get All Uzbek Dishes
```http
GET /api/v1/foods/uzbek_dishes/
```

```bash
curl -X GET 'http://localhost:8000/api/v1/foods/uzbek_dishes/' \
  -H "Authorization: Token YOUR_TOKEN"
```

#### Add Food to Nutrition Log
```http
POST /api/v1/foods/{slug}/add_to_log/
```

**Request Body:**
```json
{
  "portion_grams": 150
}
```

**Example:**
```bash
curl -X POST 'http://localhost:8000/api/v1/foods/plov/add_to_log/' \
  -H "Authorization: Token YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"portion_grams": 150}'
```

---

### 📸 FOOD RECOGNITION

#### Recognize Food from Image
```http
POST /api/v1/recognition/recognize/
```

**Request (Multipart Form Data):**
- `image`: The image file
- `portion_grams`: (optional) Portion size in grams (default: 100)

**Example with cURL:**
```bash
curl -X POST 'http://localhost:8000/api/v1/recognition/recognize/' \
  -H "Authorization: Token YOUR_TOKEN" \
  -F "image=@/path/to/food_image.jpg" \
  -F "portion_grams=120"
```

**Response (Success):**
```json
{
  "success": true,
  "recognized_food": "Plov",
  "confidence": 0.92,
  "portion_grams": 120,
  "nutrition": {
    "calories": 456,
    "protein": 14.4,
    "fat": 21.6,
    "carbohydrates": 50.4,
    "fiber": 2.4
  },
  "recognition_id": 5
}
```

#### Get Recognition History
```http
GET /api/v1/recognition/history/
```

```bash
curl -X GET 'http://localhost:8000/api/v1/recognition/history/' \
  -H "Authorization: Token YOUR_TOKEN"
```

---

### 👤 USER PROFILE & HEALTH

#### Create/Update User Profile
```http
POST /api/v1/profiles/create_or_update/
```

**Request Body:**
```json
{
  "weight": 75.5,
  "height": 175,
  "age": 30,
  "gender": "M",
  "goal": "lose",
  "activity_level": "moderate",
  "dietary_restrictions": ["vegetarian"],
  "preferred_cuisines": ["uzbek", "italian"],
  "allergies": ["peanuts"]
}
```

**Properties:**
- `gender`: "M", "F", or "O" (Other)
- `goal`: "lose", "maintain", or "gain"
- `activity_level`: "sedentary", "light", "moderate", "active", "very_active"

**Example:**
```bash
curl -X POST 'http://localhost:8000/api/v1/profiles/create_or_update/' \
  -H "Authorization: Token YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "weight": 75.5,
    "height": 175,
    "age": 30,
    "gender": "M",
    "goal": "lose",
    "activity_level": "moderate"
  }'
```

#### Get Current User Profile
```http
GET /api/v1/profiles/me/
```

```bash
curl -X GET 'http://localhost:8000/api/v1/profiles/me/' \
  -H "Authorization: Token YOUR_TOKEN"
```

#### Get Health Metrics
```http
GET /api/v1/profiles/health_metrics/
```

**Response:**
```json
{
  "bmi": 24.5,
  "daily_calorie_needs": 2150,
  "macro_targets": {
    "protein": 215.0,
    "fat": 71.7,
    "carbohydrates": 269.0
  },
  "goal": "lose",
  "activity_level": "moderate"
}
```

---

### 🍽️ MEAL PLANNING

#### Generate Daily Meal Plan
```http
POST /api/v1/meal-plans/generate_daily/
```

**Request Body:**
```json
{
  "date": "2024-03-26",
  "include_uzbek_dishes": true
}
```

**Example:**
```bash
curl -X POST 'http://localhost:8000/api/v1/meal-plans/generate_daily/' \
  -H "Authorization: Token YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "date": "2024-03-26",
    "include_uzbek_dishes": true
  }'
```

**Response:**
```json
{
  "success": true,
  "meal_plan": {
    "id": 1,
    "user": 1,
    "plan_type": "daily",
    "date_start": "2024-03-26",
    "date_end": "2024-03-26",
    "total_calories": 2150,
    "target_protein": 215.0,
    "target_fat": 71.7,
    "target_carbs": 269.0,
    "meals": [
      {
        "id": 1,
        "meal_type": "breakfast",
        "food_servings": [
          {
            "id": 1,
            "food": 2,
            "food_detail": { /*food object*/ },
            "serving_grams": 100,
            "nutrition": {
              "calories": 155,
              "protein": 13.0,
              "fat": 11.0,
              "carbohydrates": 1.1,
              "fiber": 0.0,
              "sugar": 1.1
            },
            "order": 0
          }
        ],
        "nutrition_totals": {
          "calories": 475,
          "protein": 25.0,
          "fat": 15.0,
          "carbohydrates": 65.0,
          "fiber": 3.0
        }
      }
    ],
    "total_nutrition": {
      "calories": 2150,
      "protein": 215.0,
      "fat": 71.7,
      "carbohydrates": 269.0
    }
  }
}
```

#### Generate Weekly Meal Plan
```http
POST /api/v1/meal-plans/generate_weekly/
```

**Request Body:**
```json
{
  "start_date": "2024-03-25",
  "include_uzbek_dishes": true
}
```

#### Get All Meal Plans
```http
GET /api/v1/meal-plans/
```

```bash
curl -X GET 'http://localhost:8000/api/v1/meal-plans/' \
  -H "Authorization: Token YOUR_TOKEN"
```

#### Validate Meal Plan
```http
GET /api/v1/meal-plans/{id}/validate/
```

**Response:**
```json
{
  "meal_plan_id": 1,
  "validation": {
    "is_valid": true,
    "calories": {
      "target": 2150,
      "actual": 2180,
      "difference": 30
    },
    "protein": {
      "target": 215.0,
      "actual": 218.5
    },
    "fat": {
      "target": 71.7,
      "actual": 73.2
    },
    "carbs": {
      "target": 269.0,
      "actual": 271.3
    }
  }
}
```

---

### 📊 NUTRITION LOGGING

#### Get Today's Nutrition Log
```http
GET /api/v1/nutrition-logs/today/
```

```bash
curl -X GET 'http://localhost:8000/api/v1/nutrition-logs/today/' \
  -H "Authorization: Token YOUR_TOKEN"
```

**Response:**
```json
{
  "created": false,
  "log": {
    "id": 1,
    "date": "2024-03-25",
    "total_calories": 1560,
    "total_protein": 120.5,
    "total_fat": 45.3,
    "total_carbs": 195.2,
    "water_intake_ml": 2000,
    "remaining_calories": 590,
    "progress_percentage": 72.6,
    "notes": "Good day",
    "created_at": "2024-03-25T08:00:00Z",
    "updated_at": "2024-03-25T18:30:00Z"
  }
}
```

#### Get Weekly Nutrition Summary
```http
GET /api/v1/nutrition-logs/week_summary/
```

**Response:**
```json
{
  "logs": [
    { /*detailed logs for each day*/ }
  ],
  "averages": {
    "calories": 2145,
    "protein": 215.3
  }
}
```

#### Create/Update Nutrition Log
```http
POST /api/v1/nutrition-logs/
```

**Request Body:**
```json
{
  "total_calories": 1800,
  "total_protein": 130.0,
  "total_fat": 55.0,
  "total_carbs": 225.0,
  "water_intake_ml": 2500,
  "notes": "Tracked all meals"
}
```

---

### ⚖️ WEIGHT TRACKING

#### Log Weight
```http
POST /api/v1/weight-progress/log_weight/
```

**Request Body:**
```json
{
  "weight_kg": 74.5,
  "notes": "Morning weight"
}
```

**Example:**
```bash
curl -X POST 'http://localhost:8000/api/v1/weight-progress/log_weight/' \
  -H "Authorization: Token YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "weight_kg": 74.5,
    "notes": "Morning weight"
  }'
```

#### Get Weight Trend
```http
GET /api/v1/weight-progress/trend/?days=30
```

**Query Parameters:**
- `days`: Number of days to show (default: 30)

**Response:**
```json
{
  "data": [
    {
      "id": 1,
      "date": "2024-02-25",
      "weight_kg": 76.0,
      "notes": "Starting weight"
    },
    {
      "id": 2,
      "date": "2024-03-25",
      "weight_kg": 74.5,
      "notes": "Morning weight"
    }
  ],
  "trend": -1.5,
  "period_days": 30
}
```

---

## Error Handling

All endpoints return standard HTTP status codes:

- **200 OK**: Successful request
- **201 Created**: Resource created
- **400 Bad Request**: Invalid request data
- **401 Unauthorized**: Missing or invalid authentication
- **403 Forbidden**: Insufficient permissions
- **404 Not Found**: Resource not found
- **500 Internal Server Error**: Server error

**Error Response Example:**
```json
{
  "error": "Invalid image format. Supported formats: JPG, PNG"
}
```

---

## Authentication

All endpoints (except public documentation) require authentication using token-based authentication.

### Get Token
```bash
curl -X POST http://localhost:8000/api/v1/token-auth/ \
  -H "Content-Type: application/json" \
  -d '{"username": "your_username", "password": "your_password"}'
```

### Use Token in Requests
Include the token in the `Authorization` header:
```
Authorization: Token YOUR_TOKEN_HERE
```

---

## Common Recipes

### Complete Daily Nutrition Workflow

1. **Create User Profile:**
```bash
POST /api/v1/profiles/create_or_update/
```

2. **Generate Meal Plan:**
```bash
POST /api/v1/meal-plans/generate_daily/
```

3. **Log Meals:**
```bash
POST /api/v1/foods/{slug}/add_to_log/
```

4. **Recognize Food from Image:**
```bash
POST /api/v1/recognition/recognize/
```

5. **Get Today's Summary:**
```bash
GET /api/v1/nutrition-logs/today/
```

6. **Track Weight:**
```bash
POST /api/v1/weight-progress/log_weight/
```

---

## Environment Variables Required

```bash
OPENAI_API_KEY=sk-... # For vision-based food recognition
USDA_API_KEY=... # For nutrition data lookup
GROQ_API_KEY=... # For ingredient analysis
```

---

## Rate Limiting

No rate limiting is currently implemented. Production deployments should add rate limiting.

---

## Status Codes Reference

| Code | Meaning | Example |
|------|---------|---------|
| 200  | Success | Food retrieved |
| 201  | Created | Profile created |
| 400  | Bad Request | Invalid portion size |
| 401  | Unauthorized | Missing token |
| 403  | Forbidden | Can't modify other user's data |
| 404  | Not Found | Food slug doesn't exist |
| 500  | Server Error | Unexpected error |

---

## API Versioning

Current version: **v1**

All endpoints use `/api/v1/` prefix.

Future versions will use `/api/v2/`, `/api/v3/`, etc.

---

## Support

For API issues, check:
1. Swagger documentation: `/api/docs/`
2. ReDoc documentation: `/api/redoc/`
3. Admin panel: `/admin/`
