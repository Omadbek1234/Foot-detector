from django.urls import path
from . import views

urlpatterns = [
    # Main search interface
    path('', views.index, name='index'),
    path('search/', views.search_food, name='search_food'),
    
    # Food management
    path('foods/', views.list_foods, name='list_foods'),
    path('food/<slug:slug>/', views.food_detail, name='food_detail'),
    path('food/<slug:slug>/edit/', views.edit_food, name='edit_food'),
    path('food/<slug:slug>/delete/', views.delete_food, name='delete_food'),
    
    # Add new food
    path('add-food/', views.add_food, name='add_food'),
    
    # Image management
    path('food/<slug:slug>/download-images/', views.download_images, name='download_images'),
    
    # AI-powered image recognition and ingredients
    path('upload-image/', views.upload_image_for_recognition, name='upload_image_for_recognition'),
    path('confirm-food/<str:food_name>/', views.confirm_recognized_food, name='confirm_recognized_food'),
    path('food/<slug:slug>/ingredients/', views.edit_food_ingredients, name='edit_food_ingredients'),
    path('food/<slug:slug>/download-images-ai/', views.download_images_for_food, name='download_images_ai'),
    
    # Model management
    path('retrain-model/', views.retrain_model, name='retrain_model'),
    path('api/model-status/', views.model_status, name='model_status'),
    
    # API endpoints
    path('api/check-food/', views.api_check_food, name='api_check_food'),
    path('api/complete-ingredients/', views.ai_complete_ingredients, name='ai_complete_ingredients'),
]
