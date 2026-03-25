# Testing Guide for Smart Food Management Platform

## 🧪 Manual Testing Guide

### Test 1: Search for Non-Existent Food
**Steps:**
1. Go to http://127.0.0.1:8000/
2. Type "xyzfood123" (food that doesn't exist)
3. Click Search

**Expected Result:**
- Message: "'xyzfood123' not found in database"
- Redirect to add food page
- "Add Food" button displayed

---

### Test 2: Add New Food without Images
**Steps:**
1. Follow Test 1 to get to add food page
2. Change food name to "test-apple"
3. Uncheck "Download images automatically"
4. Click "✅ Add Food"

**Expected Result:**
- Food created: "test-apple"
- Redirect to food detail page
- No images (empty gallery)
- Can edit nutrition info

---

### Test 3: Add Food with Automatic Image Download
**Steps:**
1. Go to http://127.0.0.1:8000/
2. Search for "orange" (or any food)
3. Click "Add Food"
4. Check "Download images automatically"
5. Click "✅ Add Food"
6. System downloads images (takes ~30-60 seconds)

**Expected Result:**
- Food created
- Redirect to download confirmation page
- Images downloading message
- After completion: food detail page with ~20 images
- Dataset folder created: `dataset/orange/`
- Images named: `image_001.jpg`, `image_002.jpg`, etc.

---

### Test 4: Search for Existing Food (Case-Insensitive)
**Steps:**
1. Go to http://127.0.0.1:8000/
2. Search "APPLE" (uppercase)
3. System should find "apple" (lowercase)

**Expected Result:**
- Food found
- Redirect to food detail page
- Shows all information and images

---

### Test 5: Edit Food Information
**Steps:**
1. Go to any food detail page
2. Click "✏️ Edit"
3. Fill in:
   - Category: "Fruit"
   - Description: "A healthy red apple"
   - Calories: 52
   - Protein: 0.3
   - Fat: 0.2
   - Carbohydrates: 14
4. Click "💾 Save Changes"

**Expected Result:**
- Form saves successfully
- Message: "Food updated successfully!"
- Redirect back to food detail page
- Information is updated and displayed

---

### Test 6: Download More Images
**Steps:**
1. Go to food detail page (e.g., apple)
2. Click "📸 Download More"
3. Review the dataset structure diagram
4. Click "⬇️ Start Download"

**Expected Result:**
- System downloads 20 more images
- Existing images not duplicated
- Database updated with new images
- Detail page shows increased image count

---

### Test 7: View All Foods
**Steps:**
1. Go to http://127.0.0.1:8000/foods/
2. View the table of all foods

**Expected Result:**
- Table shows all foods
- Columns: Food Name, Category, Images, Size, Created, Actions
- Quick action buttons visible
- Clickable food names

---

### Test 8: Delete Food
**Steps:**
1. Go to food detail page
2. Click "🗑️ Delete"
3. Review warning message
4. Click "✅ Yes, Delete Everything"
5. Confirm in browser alert

**Expected Result:**
- Food deleted from database
- All related images deleted
- Dataset folder deleted (dataset/food_name/)
- Redirect to homepage
- Message: "Food and dataset deleted successfully"

---

### Test 9: Admin Interface
**Steps:**
1. Go to http://127.0.0.1:8000/admin/
2. Login with superuser credentials
3. Click on "Foods"
4. View all food records

**Expected Result:**
- Admin dashboard loads
- Can see list of Food records
- Can view and edit any food
- Can filter by category and date
- Can search by name or slug

---

### Test 10: Admin - Edit Food
**Steps:**
1. In admin, click on a food record
2. Update the description field
3. Change the category
4. Click "Save"

**Expected Result:**
- Changes saved
- Success message displayed
- Redirected back to food list

---

### Test 11: Admin - View Images
**Steps:**
1. In admin, go to "Food Images"
2. View list of all images
3. Click on any image to view details

**Expected Result:**
- All images listed
- Shows food name, filename, size, date
- Can filter by food or date
- Can search by filename

---

### Test 12: Case-Insensitive Slug Generation
**Steps:**
1. Add food: "Apple Pie"
2. Check the slug in detail page URL

**Expected Result:**
- URL shows: `/food/apple-pie/`
- Slug is lowercase with hyphens
- Can search "apple pie", "APPLE PIE", "apple-pie" - all find it

---

### Test 13: API Check Food Endpoint
**Steps:**
1. In browser console, open:
   ```
   http://127.0.0.1:8000/api/check-food/?q=apple
   ```

**Expected Result:**
- Returns JSON:
   ```json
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

---

### Test 14: Special Characters in Food Name
**Steps:**
1. Try to add food: "Bok Choy" or "Café Mocha"
2. Check slug generation

**Expected Result:**
- Food added successfully
- Slug normalized properly
- Can search by original name

---

### Test 15: Large Dataset Folder
**Steps:**
1. Add food with images
2. Download more images multiple times
3. Go to food detail page

**Expected Result:**
- Image count increases
- Dataset size shown in MB
- All images accessible

---

## 🔍 Data Verification Tests

### Test Data in Database
1. Open Django shell:
   ```bash
   python manage.py shell
   ```

2. Check foods:
   ```python
   from foods.models import Food, FoodImage
   
   # List all foods
   foods = Food.objects.all()
   for food in foods:
       print(f"{food.name}: {food.image_count} images")
   
   # Get specific food
   apple = Food.objects.get(name='apple')
   print(apple.slug)  # Should be 'apple'
   
   # Count images
   images = apple.foodimage_set.all()
   print(f"Images: {images.count()}")
   ```

---

## 📁 Folder Structure Verification

After adding food "apple", verify:

```bash
# Check dataset folder exists
ls -la /home/omadbek/Desktop/create\ dataser/food_manager/dataset/apple/

# Count images
ls -1 /home/omadbek/Desktop/create\ dataser/food_manager/dataset/apple/ | wc -l

# Check image file sizes
ls -lh /home/omadbek/Desktop/create\ dataser/food_manager/dataset/apple/
```

**Expected:**
- Folder `dataset/apple/` exists
- Contains images: `image_001.jpg`, `image_002.jpg`, etc.
- All images are JPG format
- File sizes reasonable (100KB - 5MB)

---

## 🚨 Error Testing

### Test: Non-Existent Food URL
**Steps:**
1. Go to: http://127.0.0.1:8000/food/nonexistent/

**Expected Result:**
- 404 error page
- Message about food not found

---

### Test: Delete with Images
**Steps:**
1. Add food with downloaded images
2. Delete it
3. Check if folder removed

**Expected Result:**
- Food deleted
- Dataset folder completely removed
- No orphaned images

---

## 📊 Performance Tests

### Test: Search Response Time
1. Search for "apple"
2. Should respond within 100ms (instant feel)

### Test: Image Gallery Loading
1. Go to food with 20 images
2. Page should load quickly
3. Lazy loading works smoothly

---

## 🔐 Security Tests

### Test: CSRF Protection
1. Try to submit form without CSRF token
2. Should get 403 Forbidden error

### Test: Admin Login
1. Try to access /admin/ without login
2. Should redirect to login page
3. Invalid credentials should not allow access

---

## 📝 Testing Checklist

- [ ] Search for non-existent food
- [ ] Add food without images
- [ ] Add food with image download
- [ ] Search existing food (case-insensitive)
- [ ] Edit food information
- [ ] Download more images
- [ ] View all foods
- [ ] Delete food and folder
- [ ] Admin login and access
- [ ] Edit food in admin
- [ ] View images in admin
- [ ] Check slug generation
- [ ] Test API endpoint
- [ ] Verify folder structure
- [ ] Test error handling
- [ ] Check permissions

---

## 🐛 Common Test Issues

| Issue | Solution |
|-------|----------|
| Images not downloading | Check internet, check Bing not blocking |
| Folder not created | Check write permissions on dataset/ |
| Food not found by name | Try exact name, check in admin |
| Admin won't load | Check superuser created, check login |
| Database locked | Restart Django server |

---

## 📈 What to Check After Each Test

1. ✅ Database has correct record
2. ✅ Folder structure is correct
3. ✅ Images are valid JPGs
4. ✅ Messages displayed correctly
5. ✅ Redirects work properly
6. ✅ Admin shows updates
7. ✅ No errors in console

---

**All tests should pass before considering the system production-ready!**
