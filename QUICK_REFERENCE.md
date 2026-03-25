# Quick Reference Guide - AI Food Manager

## 🚀 One-Minute Setup

```bash
# 1. Make setup executable and run
chmod +x setup.sh
./setup.sh

# 2. Activate environment
source venv/bin/activate

# 3. Add API key to .env (optional)
nano .env
# Add: GROQ_API_KEY=your_key_here

# 4. Run server
python manage.py runserver

# 5. Open browser
# http://localhost:8000
```

---

## 🎯 Common Tasks

### Add a New Food

**Via Image Upload:**
```
1. Click "Recognize Image"
2. Upload photo
3. Confirm detected food name
4. Edit ingredients (AI suggests automatically)
5. Download images
Done ✓
```

**Via Manual Search:**
```
1. Search food name
2. Click "Add Food" if not found
3. Click "Use AI Completion" for ingredients
4. Download images
Done ✓
```

### Train the Model

```bash
# Terminal command (recommended)
python manage.py train_food_model

# Or via web interface
# Go to: All Foods → Retrain Model button
```

### View Model Status

```bash
# Via API endpoint
curl http://localhost:8000/api/model-status/

# Or check in terminal
python manage.py shell
>>> from foods.ml_model import get_food_model
>>> model = get_food_model()
>>> stats = model.get_dataset_stats('dataset/')
>>> print(stats)
```

---

## 🔧 API Usage

### Check if Food Exists

```python
import requests

response = requests.get('http://localhost:8000/api/check-food/?q=apple')
print(response.json())
# Output:
# {
#   "exists": true,
#   "food": {
#     "id": 1,
#     "name": "apple",
#     "slug": "apple",
#     "image_count": 12
#   }
# }
```

### Complete Ingredients with AI

```python
import requests

response = requests.post('http://localhost:8000/api/complete-ingredients/', {
    'food_name': 'Biryani',
    'partial_ingredients': ['chicken', 'rice'],
    'description': 'Indian spiced rice'
})
print(response.json())
# Returns full ingredient structure
```

### Get Model Status

```python
import requests

response = requests.get('http://localhost:8000/api/model-status/')
print(response.json())
# Output:
# {
#   "success": true,
#   "model_loaded": true,
#   "classes": ["biryani", "rice", ...],
#   "dataset_stats": {...}
# }
```

---

## 📁 File Management

### Where are images stored?

```
dataset/
├── biryani/
│   ├── biryani_1.jpg
│   ├── biryani_2.jpg
│   └── ...
├── rice/
│   ├── rice_1.jpg
│   └── ...
```

### Where is the trained model?

```
models/
├── food_model.h5          # Keras model weights
└── classes.json           # Food class names

# Load model:
from foods.ml_model import get_food_model
model = get_food_model()
```

### Where is the database?

```
db.sqlite3                  # Django SQLite database

# Reset database (careful!):
rm db.sqlite3
python manage.py migrate
```

---

## 🤖 AI Features

### Ingredient Completion

```python
from foods.ai_service import complete_ingredients

# AI generates full ingredient list
ingredients = complete_ingredients(
    food_name="Biryani"
    # partial_ingredients=["chicken", "rice"],  # Optional
    # food_description="Indian rice dish"        # Optional
)

print(ingredients)
# {
#   "name": "Biryani",
#   "ingredients": [...],
#   "nutrition_per_100g": {...},
#   "category": "grain",
#   "preparation": "Cooked"
# }
```

### Image Recognition

```python
from foods.ml_model import get_food_model

model = get_food_model()
model.load_model()  # Load trained model

result = model.predict("path/to/image.jpg")
print(result)
# {
#   'food_name': 'biryani',
#   'confidence': 0.87,
#   'all_predictions': [('biryani', 0.87), ...],
#   'recognized': True
# }
```

### Image Downloading

```python
from foods.image_search import get_image_search_service

service = get_image_search_service()
result = service.download_food_images(
    food_name="Biryani",
    dataset_path="dataset/biryani",
    num_images=10
)

print(result)
# {
#   'success': True,
#   'downloaded': 10,
#   'images': [paths...]
# }
```

---

## 🔐 Configuration

### Set API Keys

Edit `.env` file:

```bash
nano .env
```

Or set via environment:

```bash
export GROQ_API_KEY="gsk_xxxxx"
export BING_SEARCH_API_KEY="xxxxx"
python manage.py runserver
```

### Change Model Parameters

Edit `food_manager/settings.py`:

```python
EPOCHS = 20                # More training
BATCH_SIZE = 32            # More samples per step
VALIDATION_SPLIT = 0.3     # More validation data
CONFIDENCE_THRESHOLD = 0.8 # Stricter confidence
MAX_IMAGES_PER_FOOD = 15   # Download more images
```

---

## 🐛 Common Issues & Fixes

| Problem | Solution |
|---------|----------|
| `ModuleNotFoundError: tensorflow` | `pip install tensorflow` |
| `GROQ_API_KEY not configured` | Add `GROQ_API_KEY` to `.env` |
| `No food classes found` | Add foods with images first |
| `Image download fails` | Check internet, verify API keys |
| `Model not improving` | Add more images (50+ per food) |
| Database errors | `rm db.sqlite3 && python manage.py migrate` |

---

## 📊 Monitoring

### Check System Status

```bash
# Via web interface
# Visit: http://localhost:8000/api/model-status/

# Via Django shell
python manage.py shell
>>> from foods.models import Food
>>> Food.objects.count()  # Total foods
>>> Food.objects.aggregate(models.Sum('image_count'))  # Total images
```

### View Logs

```bash
# Check terminal output while server running
# Look for DEBUG messages in logs

# Or check Django logs:
python manage.py shell
>>> from django.core.cache import cache
>>> cache.get('food_model_status')
```

---

## 🎓 Learning Path

1. **Basic Usage** (15 min)
   - Setup and run server
   - Search for foods
   - Add a food manually

2. **AI Features** (30 min)
   - Upload image for recognition
   - Use AI ingredient completion
   - Download images automatically

3. **Model Training** (20 min)
   - Add 10+ foods with images
   - Train model with `train_food_model` command
   - Test recognition accuracy

4. **Advanced** (Optional)
   - Customize model architecture
   - Fine-tune hyperparameters
   - Integrate with external APIs

---

## 📚 Documentation Files

- **README_AI.md** - Complete feature overview
- **AI_SETUP_GUIDE.md** - Detailed setup & troubleshooting
- **QUICK_REFERENCE.md** - This file (quick tasks)
- **.env.example** - Configuration template

---

## 💡 Pro Tips

1. **Efficient Training**: Add 5-10 diverse images per food before training
2. **Better Recognition**: Use high-quality food photos
3. **Faster API**: Use Groq API (free, fast) for ingredient completion
4. **Bulk Operations**: Use Django shell for batch operations
5. **Model Saving**: Model saves automatically after training

---

## ✅ Checklist

Before using the system:

- [ ] Created `.env` file
- [ ] Added GROQ_API_KEY to `.env` (optional but recommended)
- [ ] Ran `python manage.py migrate`
- [ ] Started `python manage.py runserver`
- [ ] Created superuser (optional)
- [ ] Accessed `http://localhost:8000`

---

**🎉 You're all set! Start by uploading a food image!**
