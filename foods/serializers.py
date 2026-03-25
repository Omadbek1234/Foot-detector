"""
DRF Serializers for Food Management API.
Handles serialization of models to/from JSON.
"""

from rest_framework import serializers
from django.contrib.auth.models import User
from .models import (
    Food, FoodImage, UserProfile, MealPlan, MealPlanMeal, 
    MealFoodServing, RecognitionHistory, NutritionLog, WeightProgress
)


class FoodImageSerializer(serializers.ModelSerializer):
    """Serializer for food images."""
    
    class Meta:
        model = FoodImage
        fields = ['id', 'image_path', 'filename', 'file_size', 'created_at']
        read_only_fields = ['id', 'created_at']


class FoodSerializer(serializers.ModelSerializer):
    """Serializer for Food model."""
    
    images = FoodImageSerializer(source='foodimage_set', many=True, read_only=True)
    nutrition_per_serving = serializers.SerializerMethodField()
    
    class Meta:
        model = Food
        fields = [
            'id', 'name', 'slug', 'description', 'calories', 'protein', 'fat', 
            'carbohydrates', 'fiber', 'sugar', 'category', 'serving_size',
            'ingredients', 'is_uzbek_dish', 'uzbek_name', 'images', 
            'created_at', 'updated_at', 'image_count', 'nutrition_per_serving'
        ]
        read_only_fields = ['id', 'slug', 'created_at', 'updated_at', 'image_count']
    
    def get_nutrition_per_serving(self, obj):
        """Return nutrition information for the standard serving size."""
        return obj.get_nutrition_per_serving()


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model."""
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'date_joined']
        read_only_fields = ['id', 'date_joined']


class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer for UserProfile model."""
    
    user = UserSerializer(read_only=True)
    bmi = serializers.SerializerMethodField()
    daily_calorie_needs = serializers.SerializerMethodField()
    macro_targets = serializers.SerializerMethodField()
    
    class Meta:
        model = UserProfile
        fields = [
            'id', 'user', 'weight', 'height', 'age', 'gender', 'goal', 
            'activity_level', 'daily_calorie_target', 'protein_target',
            'fat_target', 'carbs_target', 'dietary_restrictions', 
            'preferred_cuisines', 'allergies', 'bmi', 'daily_calorie_needs',
            'macro_targets', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_bmi(self, obj):
        """Serialize BMI calculation."""
        return obj.calculate_bmi()
    
    def get_daily_calorie_needs(self, obj):
        """Serialize daily calorie calculation."""
        return obj.calculate_daily_calorie_needs()
    
    def get_macro_targets(self, obj):
        """Serialize macro nutrient targets."""
        return obj.calculate_macro_targets()


class MealFoodServingSerializer(serializers.ModelSerializer):
    """Serializer for food items within meals."""
    
    food_detail = FoodSerializer(source='food', read_only=True)
    nutrition = serializers.SerializerMethodField()
    
    class Meta:
        model = MealFoodServing
        fields = ['id', 'food', 'food_detail', 'serving_grams', 'nutrition', 'order']
        read_only_fields = ['id']
    
    def get_nutrition(self, obj):
        """Return nutrition for this serving."""
        return obj.get_nutrition()


class MealPlanMealSerializer(serializers.ModelSerializer):
    """Serializer for individual meals in a plan."""
    
    food_servings = MealFoodServingSerializer(many=True, read_only=True)
    nutrition_totals = serializers.SerializerMethodField()
    
    class Meta:
        model = MealPlanMeal
        fields = [
            'id', 'meal_plan', 'meal_type', 'day_of_week', 'date', 
            'food_servings', 'nutrition_totals', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_nutrition_totals(self, obj):
        """Return total nutrition for this meal."""
        return obj.get_nutrition_totals()


class MealPlanSerializer(serializers.ModelSerializer):
    """Serializer for meal plans."""
    
    meals = MealPlanMealSerializer(source='mealplan_meal', many=True, read_only=True)
    user_detail = UserSerializer(source='user', read_only=True)
    total_nutrition = serializers.SerializerMethodField()
    
    class Meta:
        model = MealPlan
        fields = [
            'id', 'user', 'user_detail', 'plan_type', 'date_start', 'date_end',
            'total_calories', 'target_protein', 'target_fat', 'target_carbs',
            'generated_by_ai', 'notes', 'meals', 'total_nutrition',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_total_nutrition(self, obj):
        """Return calculated total nutrition."""
        return obj.get_total_nutrition()


class RecognitionHistorySerializer(serializers.ModelSerializer):
    """Serializer for food recognition history."""
    
    food_detail = FoodSerializer(source='food', read_only=True)
    
    class Meta:
        model = RecognitionHistory
        fields = [
            'id', 'user', 'food', 'food_detail', 'uploaded_image',
            'recognized_food_name', 'confidence', 'portion_grams',
            'calories_recorded', 'timestamp'
        ]
        read_only_fields = ['id', 'user', 'timestamp']


class NutritionLogSerializer(serializers.ModelSerializer):
    """Serializer for daily nutrition logs."""
    
    remaining_calories = serializers.SerializerMethodField()
    progress_percentage = serializers.SerializerMethodField()
    
    class Meta:
        model = NutritionLog
        fields = [
            'id', 'user', 'date', 'total_calories', 'total_protein', 
            'total_fat', 'total_carbs', 'water_intake_ml', 'notes',
            'remaining_calories', 'progress_percentage', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'date', 'created_at', 'updated_at']
    
    def get_remaining_calories(self, obj):
        """Calculate remaining calories."""
        try:
            profile = obj.user.nutrition_profile
            return obj.get_remaining_calories(profile.daily_calorie_target)
        except:
            return 0
    
    def get_progress_percentage(self, obj):
        """Calculate progress percentage."""
        try:
            profile = obj.user.nutrition_profile
            return obj.get_progress_percentage(profile.daily_calorie_target)
        except:
            return 0


class WeightProgressSerializer(serializers.ModelSerializer):
    """Serializer for weight progress tracking."""
    
    class Meta:
        model = WeightProgress
        fields = ['id', 'user', 'date', 'weight_kg', 'notes', 'created_at']
        read_only_fields = ['id', 'user', 'date', 'created_at']
