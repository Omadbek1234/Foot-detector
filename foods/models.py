from django.db import models
from django.utils.text import slugify
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
import os
import json
from datetime import datetime, timedelta


class Food(models.Model):
    """Food model to store information about different foods."""
    
    CATEGORY_CHOICES = [
        ('vegetable', 'Vegetable'),
        ('fruit', 'Fruit'),
        ('meat', 'Meat'),
        ('dairy', 'Dairy'),
        ('grain', 'Grain'),
        ('uzbek_dish', 'Uzbek Dish'),
        ('beverage', 'Beverage'),
        ('other', 'Other'),
    ]
    
    name = models.CharField(max_length=255, unique=True, db_index=True)
    slug = models.SlugField(unique=True, db_index=True)
    description = models.TextField(blank=True, null=True)
    calories = models.IntegerField(blank=True, null=True)  # per 100g
    protein = models.FloatField(blank=True, null=True)  # in grams per 100g
    fat = models.FloatField(blank=True, null=True)  # in grams per 100g
    carbohydrates = models.FloatField(blank=True, null=True)  # in grams per 100g
    fiber = models.FloatField(blank=True, null=True)  # in grams per 100g
    sugar = models.FloatField(blank=True, null=True)  # in grams per 100g
    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES,
        blank=True,
        null=True
    )
    dataset_path = models.CharField(max_length=500, blank=True, null=True)
    ingredients = models.JSONField(default=dict, blank=True, null=True)
    is_uzbek_dish = models.BooleanField(default=False, db_index=True)
    uzbek_name = models.CharField(max_length=255, blank=True, null=True)  # Name in Uzbek
    serving_size = models.IntegerField(default=100)  # in grams
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    image_count = models.IntegerField(default=0)
    is_approved = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Foods'
        indexes = [
            models.Index(fields=['is_uzbek_dish']),
            models.Index(fields=['category']),
            models.Index(fields=['name']),
        ]
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        """Auto-generate slug from name."""
        if not self.slug:
            normalized_name = self.name.lower().strip().replace(' ', '-')
            self.slug = slugify(normalized_name)
        super().save(*args, **kwargs)
    
    def get_dataset_folder(self):
        """Return the dataset folder path for this food."""
        from django.conf import settings
        return os.path.join(settings.DATASET_ROOT, self.slug)
    
    def get_images(self):
        """Return all FoodImage objects for this food."""
        return self.foodimage_set.all().order_by('created_at')
    
    def get_images_count(self):
        """Return the count of images for this food."""
        return self.foodimage_set.count()
    
    def get_nutrition_per_serving(self, portion_grams=None):
        """Calculate nutrition for a specific portion size."""
        if portion_grams is None:
            portion_grams = self.serving_size
        
        multiplier = portion_grams / 100  # nutrition data is per 100g
        
        return {
            'calories': int(self.calories * multiplier) if self.calories else 0,
            'protein': round(self.protein * multiplier, 1) if self.protein else 0,
            'fat': round(self.fat * multiplier, 1) if self.fat else 0,
            'carbohydrates': round(self.carbohydrates * multiplier, 1) if self.carbohydrates else 0,
            'fiber': round(self.fiber * multiplier, 1) if self.fiber else 0,
            'sugar': round(self.sugar * multiplier, 1) if self.sugar else 0,
        }


class FoodImage(models.Model):
    """Store paths and metadata for food images."""
    
    food = models.ForeignKey(Food, on_delete=models.CASCADE)
    image_path = models.CharField(max_length=500)
    filename = models.CharField(max_length=255)
    file_size = models.IntegerField()  # in bytes
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
        verbose_name_plural = 'Food Images'
    
    def __str__(self):
        return f"{self.food.name} - {self.filename}"


class UserProfile(models.Model):
    """Extended user profile for nutrition tracking."""
    
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]
    
    GOAL_CHOICES = [
        ('lose', 'Lose Weight'),
        ('maintain', 'Maintain Weight'),
        ('gain', 'Gain Weight'),
    ]
    
    ACTIVITY_LEVEL_CHOICES = [
        ('sedentary', 'Sedentary (little or no exercise)'),
        ('light', 'Light (exercise 1-3 days/week)'),
        ('moderate', 'Moderate (exercise 3-5 days/week)'),
        ('active', 'Active (exercise 6-7 days/week)'),
        ('very_active', 'Very Active (physical job or training twice per day)'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='nutrition_profile')
    weight = models.FloatField(validators=[MinValueValidator(20), MaxValueValidator(300)])  # kg
    height = models.FloatField(validators=[MinValueValidator(100), MaxValueValidator(250)])  # cm
    age = models.IntegerField(validators=[MinValueValidator(10), MaxValueValidator(120)])
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    goal = models.CharField(max_length=20, choices=GOAL_CHOICES, default='maintain')
    activity_level = models.CharField(max_length=20, choices=ACTIVITY_LEVEL_CHOICES, default='moderate')
    daily_calorie_target = models.IntegerField(blank=True, null=True)
    protein_target = models.FloatField(blank=True, null=True)  # grams
    fat_target = models.FloatField(blank=True, null=True)  # grams
    carbs_target = models.FloatField(blank=True, null=True)  # grams
    dietary_restrictions = models.JSONField(default=list, blank=True)  # vegetarian, vegan, etc.
    preferred_cuisines = models.JSONField(default=list, blank=True)  # uzbek, chinese, etc.
    allergies = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = 'User Profiles'
    
    def __str__(self):
        return f"{self.user.username} - Nutrition Profile"
    
    def calculate_bmi(self):
        """Calculate BMI from weight and height."""
        height_m = self.height / 100
        bmi = self.weight / (height_m ** 2)
        return round(bmi, 1)
    
    def calculate_daily_calorie_needs(self):
        """Calculate daily calorie needs using Mifflin-St Jeor formula."""
        if self.gender == 'M':
            bmr = 10 * self.weight + 6.25 * self.height - 5 * self.age + 5
        else:
            bmr = 10 * self.weight + 6.25 * self.height - 5 * self.age - 161
        
        activity_multipliers = {
            'sedentary': 1.2,
            'light': 1.375,
            'moderate': 1.55,
            'active': 1.725,
            'very_active': 1.9,
        }
        
        tdee = bmr * activity_multipliers[self.activity_level]
        
        # Adjust for goal
        if self.goal == 'lose':
            tdee -= 500  # 500 calorie deficit for ~0.5kg/week loss
        elif self.goal == 'gain':
            tdee += 500  # 500 calorie surplus for ~0.5kg/week gain
        
        return int(tdee)
    
    def calculate_macro_targets(self):
        """Calculate recommended macro nutrient targets."""
        daily_calories = self.daily_calorie_target or self.calculate_daily_calorie_needs()
        
        # Standard macro ratios: 40% protein, 30% fat, 30% carbs
        # Adjusted based on goal
        if self.goal == 'gain':
            protein_ratio = 0.35
            fat_ratio = 0.30
            carbs_ratio = 0.35
        else:  # lose or maintain
            protein_ratio = 0.40
            fat_ratio = 0.25
            carbs_ratio = 0.35
        
        protein = (daily_calories * protein_ratio) / 4
        fat = (daily_calories * fat_ratio) / 9
        carbs = (daily_calories * carbs_ratio) / 4
        
        return {
            'protein': round(protein, 1),
            'fat': round(fat, 1),
            'carbohydrates': round(carbs, 1),
        }
    
    def save(self, *args, **kwargs):
        """Calculate targets on save."""
        if not self.daily_calorie_target:
            self.daily_calorie_target = self.calculate_daily_calorie_needs()
        super().save(*args, **kwargs)


class MealPlan(models.Model):
    """User meal plans (daily and weekly)."""
    
    PLAN_TYPE_CHOICES = [
        ('daily', 'Daily Plan'),
        ('weekly', 'Weekly Plan'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='meal_plans')
    plan_type = models.CharField(max_length=20, choices=PLAN_TYPE_CHOICES)
    date_start = models.DateField()
    date_end = models.DateField()
    total_calories = models.IntegerField()
    target_protein = models.FloatField()  # grams
    target_fat = models.FloatField()  # grams
    target_carbs = models.FloatField()  # grams
    generated_by_ai = models.BooleanField(default=True)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-date_start']
        verbose_name_plural = 'Meal Plans'
    
    def __str__(self):
        return f"{self.user.username} - {self.plan_type.title()} ({self.date_start})"
    
    def get_total_nutrition(self):
        """Calculate total nutrition from all meals in plan."""
        meals = self.mealplan_meal.all()
        total_nutrition = {
            'calories': 0,
            'protein': 0,
            'fat': 0,
            'carbohydrates': 0,
        }
        
        for meal in meals:
            nutrition = meal.get_nutrition_totals()
            for key in total_nutrition:
                total_nutrition[key] += nutrition.get(key, 0)
        
        return total_nutrition


class MealPlanMeal(models.Model):
    """Individual meals within a meal plan."""
    
    MEAL_TYPE_CHOICES = [
        ('breakfast', 'Breakfast'),
        ('lunch', 'Lunch'),
        ('dinner', 'Dinner'),
        ('snack', 'Snack'),
    ]
    
    DAY_CHOICES = [
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
        (5, 'Saturday'),
        (6, 'Sunday'),
    ]
    
    meal_plan = models.ForeignKey(MealPlan, on_delete=models.CASCADE, related_name='mealplan_meal')
    meal_type = models.CharField(max_length=20, choices=MEAL_TYPE_CHOICES)
    day_of_week = models.IntegerField(choices=DAY_CHOICES, null=True, blank=True)  # For weekly plans
    date = models.DateField(null=True, blank=True)  # For daily plans
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['meal_type']
        verbose_name_plural = 'Meal Plan Meals'
    
    def __str__(self):
        return f"{self.meal_plan} - {self.meal_type.title()}"
    
    def get_nutrition_totals(self):
        """Calculate total nutrition from all foods in this meal."""
        meal_foods = self.food_servings.all()
        total = {
            'calories': 0,
            'protein': 0,
            'fat': 0,
            'carbohydrates': 0,
            'fiber': 0,
        }
        
        for food_serving in meal_foods:
            nutrition = food_serving.get_nutrition()
            for key in total:
                total[key] += nutrition.get(key, 0)
        
        return total


class MealFoodServing(models.Model):
    """Food items in a meal with serving size."""
    
    meal = models.ForeignKey(MealPlanMeal, on_delete=models.CASCADE, related_name='food_servings')
    food = models.ForeignKey(Food, on_delete=models.CASCADE)
    serving_grams = models.IntegerField(default=100)  # portion size in grams
    order = models.IntegerField(default=0)  # for ordering foods in meal
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['order']
        verbose_name_plural = 'Meal Food Servings'
    
    def __str__(self):
        return f"{self.meal} - {self.food.name} ({self.serving_grams}g)"
    
    def get_nutrition(self):
        """Get nutrition for this specific serving."""
        return self.food.get_nutrition_per_serving(self.serving_grams)


class RecognitionHistory(models.Model):
    """Track food recognition history for each user."""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recognition_history')
    food = models.ForeignKey(Food, on_delete=models.SET_NULL, null=True)
    uploaded_image = models.ImageField(upload_to='recognition/%Y/%m/%d/')
    recognized_food_name = models.CharField(max_length=255)
    confidence = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(1)])
    portion_grams = models.IntegerField(default=100)
    calories_recorded = models.IntegerField()
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name_plural = 'Recognition History'
    
    def __str__(self):
        return f"{self.user.username} - {self.recognized_food_name} ({self.timestamp})"


class NutritionLog(models.Model):
    """Daily nutrition tracking log."""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='nutrition_logs')
    date = models.DateField(auto_now_add=True, db_index=True)
    total_calories = models.IntegerField(default=0)
    total_protein = models.FloatField(default=0)
    total_fat = models.FloatField(default=0)
    total_carbs = models.FloatField(default=0)
    water_intake_ml = models.IntegerField(default=0)  # in milliliters
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-date']
        verbose_name_plural = 'Nutrition Logs'
        unique_together = ('user', 'date')
    
    def __str__(self):
        return f"{self.user.username} - {self.date}"
    
    def get_remaining_calories(self, target_calories):
        """Get remaining calories for the day."""
        return target_calories - self.total_calories
    
    def get_progress_percentage(self, target_calories):
        """Get percentage of daily calorie goal achieved."""
        if target_calories == 0:
            return 0
        return round((self.total_calories / target_calories) * 100, 1)


class WeightProgress(models.Model):
    """Track user weight over time."""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='weight_progress')
    date = models.DateField(auto_now_add=True, db_index=True)
    weight_kg = models.FloatField(validators=[MinValueValidator(20), MaxValueValidator(300)])
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-date']
        verbose_name_plural = 'Weight Progress'
    
    def __str__(self):
        return f"{self.user.username} - {self.weight_kg}kg ({self.date})"



