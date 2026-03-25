"""
API URL Routes for Food Management System
Handles all REST API endpoints
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api import (
    FoodViewSet, FoodRecognitionViewSet, UserProfileViewSet,
    MealPlanViewSet, NutritionLogViewSet, WeightProgressViewSet
)

# Create API router
router = DefaultRouter()
router.register(r'foods', FoodViewSet, basename='api-foods')
router.register(r'recognition', FoodRecognitionViewSet, basename='api-recognition')
router.register(r'profiles', UserProfileViewSet, basename='api-profiles')
router.register(r'meal-plans', MealPlanViewSet, basename='api-meal-plans')
router.register(r'nutrition-logs', NutritionLogViewSet, basename='api-nutrition-logs')
router.register(r'weight-progress', WeightProgressViewSet, basename='api-weight-progress')

# URL patterns
urlpatterns = [
    path('v1/', include(router.urls)),
]
