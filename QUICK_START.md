# Smart Food Management Platform - Quick Start Guide

## ⚡ Quick Setup (5 minutes)

### 1. Open Terminal
```bash
cd /home/omadbek/Desktop/create\ dataser/food_manager
```

### 2. Create Virtual Environment
```bash
python3.11 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Setup Database
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### 5. Run Server
```bash
python manage.py runserver
```

### 6. Access Platform
- **Homepage**: http://127.0.0.1:8000/
- **Admin**: http://127.0.0.1:8000/admin/

---

## 🎯 Core Features

### ✅ Smart Search
- Case-insensitive food matching
- Automatic name normalization
- Indexed database queries for speed

### ✅ Auto Image Download
- Downloads from Bing Images
- 20 images per food by default
- Validates and converts to JPG
- Rate-limited for safety

### ✅ Dataset Organization
- Structure: `dataset/food_name/image_001.jpg`
- ML-ready format
- Compatible with PyTorch/TensorFlow

### ✅ Complete Admin Interface
- Manage foods and images
- View statistics
- Edit nutrition information
- Delete entries with cascading cleanup

---

## 📝 How It Works

### Searching
1. User enters food name
2. System checks database (case-insensitive)
3. **If EXISTS**: Show details and images
4. **If NOT EXISTS**: Show "Add Food" button

### Adding Food
1. Click "Add Food"
2. Confirm with checkbox to download images
3. System creates folder: `dataset/food_name/`
4. Automatically downloads images
5. Saves image metadata to database

### Editing
- Update nutrition information
- Change description
- Modify category
- Download more images

---

## 🗂️ Project Files

```
food_manager/
├── manage.py                  # Django control
├── requirements.txt           # Dependencies
├── SETUP_INSTRUCTIONS.md      # Full guide (this file)
├── QUICK_START.md            # Quick reference
├── db.sqlite3                # Database (created after migrate)
├── dataset/                  # Food images go here
├── food_manager/
│   ├── settings.py          # Configuration
│   ├── urls.py              # Main routing
│   └── wsgi.py              # Production server
└── foods/
    ├── models.py            # Food & FoodImage models
    ├── views.py             # Search, add, detail logic
    ├── urls.py              # App routing
    ├── forms.py             # Search & add forms
    ├── utils.py             # Image download, normalization
    ├── admin.py             # Admin interface
    ├── templates/foods/     # HTML templates
    │   ├── base.html
    │   ├── index.html
    │   ├── food_detail.html
    │   ├── add_food.html
    │   ├── edit_food.html
    │   ├── delete_food.html
    │   ├── download_images.html
    │   └── list_foods.html
    └── static/foods/css/
        └── style.css        # Styling
```

---

## 🔑 Key Logic

### Case-Insensitive Search
```python
food = Food.objects.filter(
    Q(name__iexact=food_name) | Q(slug=normalized_name)
).first()
```

### Name Normalization
```python
# "Apple Pie" → "apple-pie"
normalized = food_name.lower().strip().replace(' ', '-')
```

### Image Download
```python
# Downloads 20 images from Bing
# Validates with Pillow
# Saves as: image_001.jpg, image_002.jpg, ...
```

---

## 🚀 Running the Project

### Start Server
```bash
python manage.py runserver
```

### Stop Server
```
Press Ctrl+C
```

### Access Points
- **Homepage**: http://127.0.0.1:8000/
- **All Foods**: http://127.0.0.1:8000/foods/
- **Admin**: http://127.0.0.1:8000/admin/

---

## 📊 Database Models

### Food
- name (unique, indexed)
- slug (auto-generated from name)
- description
- category (vegetable, fruit, meat, dairy, grain, other)
- calories, protein, fat, carbohydrates
- dataset_path
- image_count
- created_at, updated_at

### FoodImage
- food (FK to Food)
- image_path
- filename
- file_size
- created_at

---

## 💡 Example Workflows

### Example 1: Search for Apple
```
1. Go to http://127.0.0.1:8000/
2. Type "apple"
3. Click Search
4. System checks database
5. If found: See details and images
6. If not: "Add Food" button appears
```

### Example 2: Add Banana with Images
```
1. Search "banana"
2. Not found → "Add Food"
3. Click "Add Food"
4. Check "Download images automatically"
5. Submit
6. System downloads 20 banana images
7. Folder created: dataset/banana/
```

### Example 3: Edit Nutrition Info
```
1. Go to food detail page
2. Click "✏️ Edit"
3. Fill nutrition data
4. Save changes
```

---

## ⚙️ Configuration

Edit `food_manager/settings.py`:

```python
# Number of images to download
IMAGES_PER_FOOD = 20

# Download timeout (seconds)
IMAGE_DOWNLOAD_TIMEOUT = 10

# Max file size (bytes)
MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5 MB
```

---

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| Module not found | `pip install -r requirements.txt` |
| Database error | `python manage.py migrate` |
| Admin not working | `python manage.py createsuperuser` |
| Images not downloading | Check internet, increase timeout |
| Static files missing | Already included, CSS from CDN |

---

## 📚 What's Included

✅ Complete Django project
✅ Database models & migrations
✅ Image downloading (Bing Images)
✅ Image validation & conversion
✅ Form handling
✅ Admin interface
✅ Responsive HTML templates
✅ Beautiful CSS styling
✅ Utility functions
✅ Error handling
✅ Logging

---

## 🎓 ML Integration

The dataset structure is ML-ready:

```python
# PyTorch example
from torchvision import datasets

dataset = datasets.ImageFolder('dataset/')
# Automatically uses folder names as class labels
```

---

## 📞 API Endpoints

```
GET  /                          # Homepage
POST /search/                   # Search food
GET  /food/<slug>/              # View food detail
GET  /food/<slug>/edit/         # Edit food form
POST /food/<slug>/edit/         # Save edits
GET  /food/<slug>/delete/       # Delete confirmation
POST /food/<slug>/delete/       # Delete food
GET  /add-food/                 # Add food form
POST /add-food/                 # Create food
GET  /food/<slug>/download-images/  # Download form
POST /food/<slug>/download-images/  # Start download
GET  /api/check-food/?q=name    # API check
GET  /foods/                    # List all foods
GET  /admin/                    # Admin panel
```

---

**Ready to use! Just activate venv and run `python manage.py runserver`** 🎉
