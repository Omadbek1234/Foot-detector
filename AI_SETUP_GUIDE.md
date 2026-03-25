# AI Food Manager - Complete Setup & Usage Guide

## Overview

This is a comprehensive AI-powered food management system that combines Django, TensorFlow, and LLM APIs to create an intelligent food recognition and ingredient management platform.

### Key Features

1. **Food Image Recognition** - Upload images and AI identifies the food
2. **Intelligent Ingredient Completion** - AI auto-completes ingredient lists  
3. **Automatic Image Downloading** - Fetches food images from multiple sources
4. **Model Training** - CNN-based model that learns from your dataset
5. **Structured Data Storage** - Clean JSON format for ingredients
6. **Web Interface** - User-friendly Django interface

---

## Installation & Setup

### 1. Prerequisites

- Python 3.8+
- pip (Python package manager)
- Virtual environment (recommended)

### 2. Create Virtual Environment

```bash
cd /home/omadbek/Desktop/create\ dataser/food_manager
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```bash
cat > .env << EOF
# Groq API (free LLM API - get from https://console.groq.com)
GROQ_API_KEY=your_groq_api_key_here

# Bing Image Search API (optional - get from Azure Portal)
BING_SEARCH_API_KEY=your_bing_key_here

# Pexels API (optional - get from https://www.pexels.com/api/)
PEXELS_API_KEY=your_pexels_key_here
EOF
```

**Note:** You can use the system with just the Groq API. It will fall back to free services (Unsplash, Pexels).

### 5. Setup Database

```bash
python manage.py migrate
```

### 6. Create Superuser (Optional)

```bash
python manage.py createsuperuser
```

---

## Usage Guide

### Option 1: Search for Existing Food

1. Go to home page: `http://localhost:8000/`
2. Enter a food name
3. If exists → see details and images
4. If not → add to database

### Option 2: Upload Image for Recognition

1. Click "Upload Image" button
2. Select a food photo
3. AI model predicts the food
4. If confident (≥75%) → shows food details
5. If uncertain → ask you to confirm

**First Time Setup:**
- First time you upload, model may not be trained
- Retrain model after adding 10+ food entries

### Option 3: Add New Food Manually

1. Click "Add Food"
2. Enter food name
3. **AI Auto-Completes Ingredients:**
   - Click "Use AI Completion" 
   - Groq API generates full ingredient list with nutrition
   - Edit as needed
4. Download images automatically
5. Images saved to dataset for model training

---

## API Keys Setup

### Getting Groq API Key (FREE - Recommended)

```bash
# 1. Go to: https://console.groq.com
# 2. Sign up (free)
# 3. Get API key
# 4. Add to .env:
#    GROQ_API_KEY=gsk_xxxxxxxxxxxx
```

### Getting Bing Image Search API (Optional)

```bash
# 1. Go to: https://portal.azure.com
# 2. Create "Bing Search v7" resource (free tier available)
# 3. Get API key
# 4. Add to .env:
#    BING_SEARCH_API_KEY=your_key
```

### Using Without API Keys

- Groq ingredients: Falls back to template (user can edit)
- Images: Uses free Unsplash/Pexels APIs automatically

---

## Model Training

### Option 1: Using Management Command

```bash
# Train model with defaults
python manage.py train_food_model

# Custom parameters
python manage.py train_food_model --epochs 20 --batch-size 32
```

### Option 2: Using Web Interface

1. Add at least 10 food items with images
2. Go to "All Foods" page
3. Click "Retrain Model" button

### Option 3: Automatic Training

- Model retrains automatically when you download images for a new food

---

## Project Structure

```
food_manager/
├── foods/
│   ├── templates/foods/
│   │   ├── upload_image.html              # Image upload UI
│   │   ├── edit_food_ingredients.html     # Ingredient editor
│   │   ├── confirm_food_recognition.html  # Recognition confirmation
│   │   └── download_images_ai.html        # Image download UI
│   ├── management/commands/
│   │   └── train_food_model.py            # Model training command
│   ├── ai_service.py                      # LLM integration (Groq API)
│   ├── ml_model.py                        # TensorFlow CNN model
│   ├── image_search.py                    # Image search (Bing/Unsplash)
│   ├── models.py                          # Django models + JSONField for ingredients
│   ├── views.py                           # All view handlers
│   ├── forms.py                           # Django forms
│   └── urls.py                            # URL routing
├── dataset/
│   ├── food_name_1/
│   │   ├── img1.jpg
│   │   └── info.json
│   └── food_name_2/
│       ├── img1.jpg
│       └── info.json
├── models/
│   ├── food_model.h5                      # Trained model
│   └── classes.json                       # Food class labels
├── requirements.txt                       # Python dependencies
├── manage.py                              # Django management script
└── .env                                   # API keys (create this)
```

---

## Key Components Explained

### 1. AI Service (ai_service.py)

**Ingredient Completion:**
```python
from foods.ai_service import complete_ingredients

# AI completes partial ingredients
result = complete_ingredients(
    food_name="Chicken Biryani",
    partial_ingredients=["chicken", "rice"],
    food_description="Indian rice dish"
)
# Returns structured JSON with full ingredients + nutrition
```

### 2. ML Model (ml_model.py)

**Image Recognition:**
```python
from foods.ml_model import get_food_model

model = get_food_model()
prediction = model.predict("/path/to/image.jpg")
# Returns: {
#   'food_name': 'biryani',
#   'confidence': 0.85,
#   'all_predictions': [('biryani', 0.85), ('rice', 0.08)],
#   'recognized': True  # confidence >= 0.75
# }
```

**Model Training:**
```python
model.train(
    dataset_root="/path/to/dataset",
    epochs=10,
    batch_size=16
)
```

### 3. Image Search (image_search.py)

**Download Images:**
```python
from foods.image_search import get_image_search_service

service = get_image_search_service()
result = service.download_food_images(
    food_name="Biryani",
    dataset_path="/path/to/dataset/biryani",
    num_images=10
)
# Downloads from: Bing API → Unsplash → Pexels
```

### 4. Django Models

**Food Model with Ingredients:**
```python
class Food(models.Model):
    name = CharField(unique=True)
    ingredients = JSONField()  # Structured ingredient data
    calories = IntegerField()
    protein = FloatField()
    # ... nutrition fields
    
    # Use: food.ingredients returns:
    # {
    #   "name": "Biryani",
    #   "ingredients": [...],
    #   "nutrition_per_100g": {...},
    #   "category": "grain"
    # }
```

---

## Workflow Examples

### Example 1: Add New Food via Image Upload

```
1. User uploads image → upload_image.html
2. ML model predicts → ml_model.py:predict()
3. If confident:
   - Show food detail
4. If uncertain:
   - Ask user to confirm → confirm_food_recognition.html
5. User confirms name
6. AI completes ingredients → ai_service.py:complete_ingredients()
7. User edits ingredients → edit_food_ingredients.html
8. AI downloads images → image_search.py:download_food_images()
9. Images saved to dataset/food_name/
10. Model updates with new data
```

### Example 2: Complete Workflow

```
Step 1: Add Food
$ python manage.py shell
>>> from foods.models import Food
>>> food = Food(name="Biryani")
>>> food.save()

Step 2: Get AI Ingredients
$ python manage.py shell
>>> from foods.ai_service import complete_ingredients
>>> ing = complete_ingredients("Biryani")
>>> food.ingredients = ing
>>> food.save()

Step 3: Download Images
$ python manage.py shell
>>> from foods.image_search import get_image_search_service
>>> service = get_image_search_service()
>>> service.download_food_images("Biryani", "dataset/biryani")

Step 4: Train Model
$ python manage.py train_food_model --epochs 10

Step 5: Test Recognition
Upload image → Model predicts "Biryani" with 85% confidence ✓
```

---

## Troubleshooting

### Model Not Training
```
Error: "No food classes found in dataset"
Fix: Add food with images first
$ python manage.py shell
>>> # Add foods and download images via web interface
>>> # Or run: python manage.py train_food_model
```

### AI Ingredients Not Working
```
Error: "GROQ_API_KEY not configured"
Fix: Add to .env file
GROQ_API_KEY=your_key_here

Or: Falls back to template (user can fill manually)
```

### Image Download Issues
```
Error: "No images downloaded"
Possible causes:
1. Internet connection issue
2. API key invalid
3. Food name too obscure

Solutions:
- Check internet connection
- Verify API keys in .env
- Try different food names
- Use Unsplash/Pexels (free, no key needed)
```

### TensorFlow Import Error
```
Error: "No module named 'tensorflow'"
Fix: Reinstall TensorFlow
$ pip install --upgrade tensorflow
```

---

## Running the Server

```bash
# Start development server
python manage.py runserver

# Access at: http://localhost:8000

# With custom port
python manage.py runserver 8080
```

---

## Database Reset

```bash
# Delete all data (WARNING: destructive)
rm db.sqlite3
python manage.py migrate

# Delete trained model
rm -rf models/

# Delete all datasets
rm -rf dataset/
```

---

## Advanced Configuration

Edit `food_manager/settings.py`:

```python
# Model training parameters
EPOCHS = 10
BATCH_SIZE = 16
VALIDATION_SPLIT = 0.2
CONFIDENCE_THRESHOLD = 0.75

# Image settings
MAX_IMAGES_PER_FOOD = 10
IMAGE_DOWNLOAD_TIMEOUT = 10

# Dataset path
DATASET_ROOT = BASE_DIR / 'dataset'

# Model path
FOOD_MODEL_PATH = BASE_DIR / 'models' / 'food_model.h5'
```

---

## API Endpoints

```
GET  /                           # Home page
POST /search/                    # Search food
GET  /upload-image/              # Upload image UI
POST /upload-image/              # Process upload
POST /confirm-food/<name>/       # Confirm recognized food
GET  /food/<slug>/ingredients/   # Edit ingredients UI
POST /food/<slug>/ingredients/   # Save ingredients
POST /food/<slug>/download-images-ai/  # Download images
POST /retrain-model/             # Retrain model
GET  /api/model-status/          # Model info
POST /api/complete-ingredients/  # AI ingredient completion
```

---

## Next Steps

1. ✅ Install dependencies
2. ✅ Set up .env with API keys
3. ✅ Run migrations
4. ✅ Start server
5. Add foods and images
6. Train model
7. Upload images for recognition

---

## Support & Documentation

- **Framework Docs:** https://docs.djangoproject.com/
- **TensorFlow Docs:** https://www.tensorflow.org/
- **Groq API:** https://console.groq.com/docs
- **Project Issues:** Check logs in terminal

---

**Happy Food Management! 🍲**
