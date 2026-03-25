# 🚀 START HERE - Quick Setup Guide

## ⚡ 5-Minute Quick Start

### Step 1: Navigate to Project
```bash
cd /home/omadbek/Desktop/create\ dataser/food_manager
```

### Step 2: Make Setup Script Executable
```bash
chmod +x setup.sh
```

### Step 3: Run Setup (Automated)
```bash
./setup.sh
```

The script will:
- ✅ Create virtual environment
- ✅ Install all dependencies
- ✅ Setup database
- ✅ Create .env file (if needed)
- ✅ Show next steps

### Step 4: Activate Virtual Environment
```bash
source venv/bin/activate
```

### Step 5: Add API Key (Optional)
```bash
nano .env
```

Add this line:
```
GROQ_API_KEY=your_groq_api_key_here
```

Get free key from: https://console.groq.com

### Step 6: Start Server
```bash
python manage.py runserver
```

### Step 7: Open Browser
```
http://localhost:8000
```

## 🎯 First Use Walkthrough

### Option A: Upload Food Image (Recommended)
1. Click **"Recognize Image"** button
2. Select a food photo
3. Wait for AI prediction
4. Confirm or correct food name
5. AI generates ingredients (click "Use AI Completion")
6. Review ingredients, edit if needed
7. Click "Save Ingredients"
8. Download images automatically
9. **Done!** Food added to system

### Option B: Search & Add Manually
1. Enter food name in search box
2. If not found, click "Add Food"
3. Enter food name
4. Go to "Edit Food"
5. Click "Use AI Completion" for ingredients
6. Save ingredients
7. Download images
8. **Done!**

## ⚠️ Troubleshooting First-Time Setup

### Issue: "No module named 'django'"
**Solution:** Make sure virtual environment is activated
```bash
source venv/bin/activate
```

### Issue: "GROQ_API_KEY not configured"
**Solution:** This is fine, system will use template format
- Ingredients show as editable template
- You can fill in manually
- Optional: Get free key from https://console.groq.com

### Issue: "Port 8000 already in use"
**Solution:** Use different port
```bash
python manage.py runserver 8080
# Then visit: http://localhost:8080
```

### Issue: Database error
**Solution:** Reset database
```bash
rm db.sqlite3
python manage.py migrate
```

## 📁 Important Files

```
setup.sh              ← Run this first!
.env                  ← Add API keys here
requirements.txt      ← Dependencies list
README_AI.md          ← Complete guide
QUICK_REFERENCE.md    ← Quick tasks
```

## 🎓 Documentation Guide

| Need | Read |
|------|------|
| "How do I get started?" | This file! |
| "What are all features?" | README_AI.md |
| "How do I use [feature]?" | QUICK_REFERENCE.md |
| "I need detailed setup" | AI_SETUP_GUIDE.md |
| "Technical details?" | IMPLEMENTATION_SUMMARY.md |

## ✅ Checklist Before Starting

- [ ] Navigated to project folder
- [ ] Made setup.sh executable (`chmod +x setup.sh`)
- [ ] Ran `./setup.sh`
- [ ] Virtual environment activated
- [ ] Server running (`python manage.py runserver`)
- [ ] Browser open to http://localhost:8000

## 🔑 API Keys (Optional)

Get free key from: https://console.groq.com

Add to `.env`:
```
GROQ_API_KEY=gsk_your_key_here
```

System works without it (falls back to templates).

## 🎯 What to Do Next

1. **Immediate** (now)
   - Set up via `./setup.sh`
   - Start server
   - Visit http://localhost:8000

2. **First 5 minutes**
   - Upload a food image
   - Let AI recognize it
   - Confirm or correct name
   - Save automatically

3. **Next 10 minutes**
   - Add 2-3 more foods
   - Download images for each
   - Explore the interface

4. **Later**
   - Train the model
   - Upload more foods
   - Improve recognition

## 💡 Pro Tips

- **Better images**: Use high-quality food photos
- **Faster training**: Add 5-10 images per food
- **Free images**: System automatically downloads from Unsplash
- **Model improvements**: Each new food makes predictions better

## 🆘 Need Help?

1. **First time setup?** → You're reading it!
2. **Feature questions?** → See QUICK_REFERENCE.md
3. **Installation issues?** → See AI_SETUP_GUIDE.md
4. **Technical details?** → See IMPLEMENTATION_SUMMARY.md
5. **Error in terminal?** → Read the error message carefully

## 🎉 Ready?

```bash
chmod +x setup.sh
./setup.sh
```

Then visit: **http://localhost:8000**

Enjoy! 🍲✨
