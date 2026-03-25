# Smart Food Management Platform - Setup Instructions

## Project Overview

A complete Django-based SMART food management platform that allows users to:
- Search for foods in the database (case-insensitive)
- Automatically add new foods with image downloads from Bing Images
- Organize images in an ML-ready dataset structure
- Store and manage nutritional information
- Access a fully functional Django admin interface

## System Architecture

### Directory Structure
```
food_manager/
├── manage.py                    # Django management script
├── requirements.txt             # Python dependencies
├── db.sqlite3                   # SQLite database (created after migration)
├── dataset/                     # Food image datasets
│   ├── apple/
│   │   ├── image_001.jpg
│   │   ├── image_002.jpg
│   │   └── ...
│   └── banana/
│       ├── image_001.jpg
│       └── ...
├── food_manager/                # Django project settings
│   ├── __init__.py
│   ├── settings.py             # Main configuration
│   ├── urls.py                 # URL routing
│   └── wsgi.py                 # WSGI application
└── foods/                       # Main Django app
    ├── migrations/              # Database migrations
    ├── templates/foods/         # HTML templates
    ├── static/foods/css/        # CSS stylesheets
    ├── models.py               # Database models
    ├── views.py                # View logic
    ├── urls.py                 # App-specific URL routing
    ├── forms.py                # Django forms
    ├── utils.py                # Utility functions
    ├── admin.py                # Admin interface
    └── apps.py                 # App configuration
```

## Installation & Setup (Step-by-Step)

### Step 1: Create Virtual Environment

```bash
# Navigate to project directory
cd /home/omadbek/Desktop/create\ dataser/food_manager

# Create virtual environment (Python 3.11)
python3.11 -m venv venv

# Activate virtual environment
source venv/bin/activate
# On Windows: venv\Scripts\activate
```

### Step 2: Install Dependencies

```bash
# Upgrade pip
pip install --upgrade pip

# Install all requirements
pip install -r requirements.txt
```

### Step 3: Initialize Database

```bash
# Create migrations
python manage.py makemigrations

# Apply migrations to database
python manage.py migrate
```

### Step 4: Create Superuser (Admin Account)

```bash
python manage.py createsuperuser
```

When prompted, enter:
- Username: (your choice, e.g., "admin")
- Email: (your email)
- Password: (secure password)

### Step 5: Run Development Server

```bash
python manage.py runserver
```

Server will start at: **http://127.0.0.1:8000/**

## How to Use the Platform

### Accessing the Web Interface

1. **Homepage (Search)**: http://127.0.0.1:8000/
   - Enter food name to search
   - System checks if food exists in database

2. **Food Detail Page**: http://127.0.0.1:8000/food/<slug>/
   - View food information
   - See downloaded images
   - View nutrition information
   - Edit or delete food

3. **Admin Interface**: http://127.0.0.1:8000/admin/
   - Login with superuser credentials
   - Manage Food and FoodImage records
   - View system statistics

4. **All Foods**: http://127.0.0.1:8000/foods/
   - List all foods in database
   - Quick access to all entries

### Workflow: Adding a New Food

1. Go to homepage
2. Enter food name (e.g., "apple")
3. Click "Search"
4. System responds:
   - **If found**: Shows food details and images
   - **If not found**: Shows "Add Food" button
5. Click "Add Food" to create entry
6. Choose whether to download images automatically
7. Images download from Bing Images (takes ~30-60 seconds)
8. Dataset folder created: `dataset/apple/`
9. Can now edit nutrition info

### Case-Insensitive Search

The system normalizes food names:
- "Apple" → "apple"
- "Chicken Breast" → "chicken-breast"
- Spaces replaced with hyphens
- All lowercase for consistency

## Database Models

### Food Model
- **name**: Food name (unique, indexed)
- **slug**: URL-friendly identifier (auto-generated)
- **description**: Text description
- **calories**: Per 100g
- **protein**: Per 100g (grams)
- **fat**: Per 100g (grams)
- **carbohydrates**: Per 100g (grams)
- **category**: Choose from (vegetable, fruit, meat, dairy, grain, other)
- **dataset_path**: Path to image folder
- **image_count**: Number of downloaded images
- **created_at**: Auto timestamp
- **updated_at**: Auto timestamp

### FoodImage Model
- **food**: Foreign key to Food
- **image_path**: Full path to image file
- **filename**: Image filename
- **file_size**: Size in bytes
- **created_at**: Auto timestamp

## Core Features Explained

### 1. Smart Search (Case-Insensitive)
```python
# From views.py - search_food()
food = Food.objects.filter(
    Q(name__iexact=food_name) | Q(slug=normalized_name)
).first()
```
- Case-insensitive matching using `__iexact`
- Also matches by normalized slug
- Returns exact match or None

### 2. Image Download (Bing Images)
```python
# From utils.py - download_food_images_bing()
downloader.download(
    query=food_name,
    limit=20,  # Downloads 20 images
    timeout=10,
    ...
)
```
- Uses `bing-image-downloader` library
- Downloads 20 images per food
- Validates each image with Pillow
- Converts to JPG format
- Saves with consistent naming: `image_001.jpg`, etc.

### 3. Dataset Organization
```
dataset/
└── apple/              # Slug-based folder name
    ├── image_001.jpg   # Consistent numbering
    ├── image_002.jpg
    └── image_003.jpg
```
- ML-ready format
- Compatible with image classification training
- Can be directly used with PyTorch/TensorFlow

### 4. Food Name Normalization
```python
# From utils.py
def normalize_food_name(food_name):
    normalized = food_name.lower().strip().replace(' ', '-')
    return normalized
```
- Converts to lowercase
- Removes whitespace
- Replaces spaces with hyphens

## Configuration Settings

Edit `food_manager/settings.py` to customize:

```python
# Number of images to download per food
IMAGES_PER_FOOD = 20

# Download timeout in seconds
IMAGE_DOWNLOAD_TIMEOUT = 10

# Maximum image size (5 MB)
MAX_IMAGE_SIZE = 5 * 1024 * 1024

# Dataset root folder
DATASET_ROOT = BASE_DIR / 'dataset'
```

## API Endpoints

### 1. Search Food (POST)
```
POST /search/
Parameters: food_name
Response: Redirects to food detail or add food page
```

### 2. Check Food (GET - AJAX)
```
GET /api/check-food/?q=apple
Response: JSON
{
  "exists": true,
  "food": {
    "id": 1,
    "name": "apple",
    "slug": "apple",
    "image_count": 20
  }
}
```

## Important Notes

### No Absolute Paths
- All paths use Django's `BASE_DIR` or settings
- Works on any system (Windows, Mac, Linux)
- Relative paths ensure portability

### Rate Limiting
- Image downloads have timeout (10 seconds)
- File size validation before saving (5 MB max)
- Bing-image-downloader includes built-in rate limiting

### Database
- SQLite used by default (no setup required)
- Can be changed to PostgreSQL/MySQL in settings.py
- Database file: `db.sqlite3`

## Troubleshooting

### Issue: `ModuleNotFoundError: No module named 'bing_image_downloader'`
**Solution:**
```bash
pip install bing-image-downloader
```

### Issue: Images not downloading
**Solution:**
1. Check internet connection
2. Increase timeout in settings.py
3. Bing may have blocked requests - try again later

### Issue: Static files not loading
**Solution:**
```bash
python manage.py collectstatic
```

### Issue: Permission denied when creating folders
**Solution:**
```bash
chmod 755 /home/omadbek/Desktop/create\ dataser/food_manager/dataset
```

## Running Commands

### Common Django Commands

```bash
# Create superuser
python manage.py createsuperuser

# Make migrations after model changes
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Collect static files
python manage.py collectstatic

# Shell (interactive Python with Django context)
python manage.py shell

# Check for issues
python manage.py check
```

## Example Usage Scenarios

### Scenario 1: Add Apple with Images
1. Go to http://127.0.0.1:8000/
2. Type "apple" → Click Search
3. Not found → "Add Food" button appears
4. Click "Add Food"
5. Check "Download images automatically"
6. Click "✅ Add Food"
7. System downloads 20 apple images
8. Dataset created: `dataset/apple/`
9. Can edit nutrition info on detail page

### Scenario 2: Search Existing Food
1. Go to homepage
2. Type "apple" (or "APPLE", "Apple")
3. System finds existing entry
4. Shows food details and images
5. Can edit, download more images, or delete

### Scenario 3: Access Admin Panel
1. Go to http://127.0.0.1:8000/admin/
2. Login with superuser credentials
3. View and manage all foods and images
4. Change food information
5. Export data if needed

## ML-Readiness Features

This system is designed for machine learning integration:

✅ **Dataset Structure**: Standard folder-per-category layout
✅ **Image Consistency**: All converted to JPG, consistent naming
✅ **Metadata**: Stored in database for easy querying
✅ **Scalability**: Can handle hundreds of food types
✅ **Export-Ready**: Can export food lists as CSV

### Future ML Integration Example:
```python
# Training with PyTorch (example)
from torchvision import datasets, transforms

# Uses the dataset folder structure directly
train_dataset = datasets.ImageFolder(
    root='dataset/',
    transform=transforms.ToTensor()
)
```

## File Permissions & Locations

All relative to project root:
- Database: `db.sqlite3`
- Images: `dataset/`
- Static files: `foods/static/`
- Templates: `foods/templates/`

No absolute paths used anywhere!

## Performance Tips

1. **Image Download**: First run takes time (20 images × ~5 seconds each)
2. **Large Datasets**: As dataset grows, use pagination (already supported)
3. **Database Queries**: Indexed on `name` and `slug` for fast searches
4. **Static Files**: Use CDN in production (Bootstrap 5 already from CDN)

## Production Deployment

To deploy to production:

1. Set `DEBUG = False` in settings.py
2. Set `ALLOWED_HOSTS = ['yourdomain.com']`
3. Generate new `SECRET_KEY`
4. Use PostgreSQL instead of SQLite
5. Collect static files: `python manage.py collectstatic`
6. Use Gunicorn or uWSGI as app server
7. Set up Nginx as reverse proxy

## License & Attribution

- Django: Web framework
- Bing-image-downloader: Image downloading
- Pillow: Image processing
- Bootstrap 5: Frontend styling
- SQLite: Database

---

**Version**: 1.0
**Last Updated**: January 7, 2026
**Status**: Production Ready

For issues or improvements, modify the code as needed!
