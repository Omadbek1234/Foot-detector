#!/bin/bash
# Quick Start Script for AI Food Manager
# This script sets up and runs the project

set -e  # Exit on error

echo "========================================="
echo "AI Food Manager - Quick Start"
echo "========================================="

# Check Python version
echo "Checking Python version..."
python3 --version

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Create .env if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo ""
    echo "⚠️  IMPORTANT: Edit .env file and add your API keys:"
    echo "   nano .env"
    echo ""
fi

# Run migrations
echo "Running database migrations..."
python manage.py migrate

# Create dataset directory
echo "Creating dataset directory..."
mkdir -p dataset models

# Create superuser if needed
echo ""
echo "Do you want to create a superuser? (y/n)"
read -r create_superuser
if [ "$create_superuser" = "y" ]; then
    python manage.py createsuperuser
fi

echo ""
echo "========================================="
echo "Setup Complete! ✓"
echo "========================================="
echo ""
echo "Next steps:"
echo "1. Edit .env file with your API keys:"
echo "   nano .env"
echo ""
echo "2. Start the development server:"
echo "   python manage.py runserver"
echo ""
echo "3. Open browser:"
echo "   http://localhost:8000"
echo ""
echo "4. Add foods and train the model:"
echo "   python manage.py train_food_model"
echo ""
echo "For detailed guide, see: AI_SETUP_GUIDE.md"
echo ""
