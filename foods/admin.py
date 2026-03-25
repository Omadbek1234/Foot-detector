from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Food, FoodImage, UserProfile, MealPlan, MealPlanMeal, 
    MealFoodServing, RecognitionHistory, NutritionLog, WeightProgress
)


@admin.register(Food)
class FoodAdmin(admin.ModelAdmin):
    """Admin interface for Food model."""
    
    list_display = ('name', 'category_badge', 'uzbek_status', 'calories', 'image_count', 'created_at')
    list_filter = ('category', 'is_uzbek_dish', 'is_approved', 'created_at')
    search_fields = ('name', 'uzbek_name', 'description')
    readonly_fields = ('slug', 'created_at', 'updated_at')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'uzbek_name', 'description', 'category')
        }),
        ('Nutrition Information', {
            'fields': ('calories', 'protein', 'fat', 'carbohydrates', 'fiber', 'sugar', 'serving_size'),
        }),
        ('Uzbek Dish Information', {
            'fields': ('is_uzbek_dish',),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('is_approved',),
        }),
        ('Dataset Information', {
            'fields': ('dataset_path', 'image_count', 'ingredients'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def category_badge(self, obj):
        """Display category as a colored badge."""
        colors = {
            'meat': '#FF6B6B',
            'vegetable': '#51CF66',
            'fruit': '#FFD93D',
            'dairy': '#6C5CE7',
            'grain': '#A29BFE',
            'uzbek_dish': '#FF7675',
            'beverage': '#0984E3',
            'other': '#95A5A6',
        }
        color = colors.get(obj.category, '#95A5A6')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 5px 10px; border-radius: 3px;">{}</span>',
            color,
            obj.get_category_display() if obj.category else 'N/A'
        )
    category_badge.short_description = 'Category'
    
    def uzbek_status(self, obj):
        """Display Uzbek dish status."""
        if obj.is_uzbek_dish:
            return format_html('<span style="color: #FF7675;">✓ Uzbek Dish</span>')
        return '-'
    uzbek_status.short_description = 'Uzbek Dish'


@admin.register(FoodImage)
class FoodImageAdmin(admin.ModelAdmin):
    """Admin interface for FoodImage model."""
    
    list_display = ('food', 'filename', 'file_size_kb', 'created_at')
    list_filter = ('food', 'created_at')
    search_fields = ('food__name', 'filename')
    readonly_fields = ('created_at', 'file_size')
    
    fieldsets = (
        ('Image Information', {
            'fields': ('food', 'filename', 'image_path', 'file_size')
        }),
        ('Metadata', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def file_size_kb(self, obj):
        return f"{obj.file_size / 1024:.1f} KB"
    file_size_kb.short_description = 'File Size'


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """Admin interface for UserProfile model."""
    
    list_display = ('user', 'weight', 'height', 'bmi_display', 'goal', 'activity_level', 'created_at')
    list_filter = ('gender', 'goal', 'activity_level', 'created_at')
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('created_at', 'updated_at', 'daily_calorie_target')
    
    fieldsets = (
        ('User Information', {
            'fields': ('user',)
        }),
        ('Physical Information', {
            'fields': ('weight', 'height', 'age', 'gender')
        }),
        ('Goals and Activity', {
            'fields': ('goal', 'activity_level')
        }),
        ('Nutrition Targets', {
            'fields': ('daily_calorie_target', 'protein_target', 'fat_target', 'carbs_target'),
            'classes': ('collapse',)
        }),
        ('Preferences', {
            'fields': ('dietary_restrictions', 'preferred_cuisines', 'allergies'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def bmi_display(self, obj):
        bmi = obj.calculate_bmi()
        if bmi < 18.5:
            color = '#3498DB'
            status = 'Underweight'
        elif bmi < 25:
            color = '#51CF66'
            status = 'Normal'
        elif bmi < 30:
            color = '#FFD93D'
            status = 'Overweight'
        else:
            color = '#FF6B6B'
            status = 'Obese'
        
        return format_html(
            '<span style="color: {}; font-weight: bold;">{} ({})</span>',
            color,
            bmi,
            status
        )
    bmi_display.short_description = 'BMI'


@admin.register(MealPlan)
class MealPlanAdmin(admin.ModelAdmin):
    """Admin interface for MealPlan model."""
    
    list_display = ('user', 'plan_type', 'date_range', 'total_calories', 'created_at')
    list_filter = ('plan_type', 'created_at', 'generated_by_ai')
    search_fields = ('user__username', 'notes')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Plan Information', {
            'fields': ('user', 'plan_type', 'date_start', 'date_end')
        }),
        ('Nutrition Targets', {
            'fields': ('total_calories', 'target_protein', 'target_fat', 'target_carbs')
        }),
        ('Generation', {
            'fields': ('generated_by_ai', 'notes'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def date_range(self, obj):
        return f"{obj.date_start} to {obj.date_end}"
    date_range.short_description = 'Date Range'


@admin.register(MealPlanMeal)
class MealPlanMealAdmin(admin.ModelAdmin):
    """Admin interface for MealPlanMeal model."""
    
    list_display = ('meal_plan', 'meal_type', 'date', 'food_count', 'meal_calories')
    list_filter = ('meal_type', 'created_at')
    search_fields = ('meal_plan__user__username',)
    readonly_fields = ('created_at', 'updated_at')
    
    def food_count(self, obj):
        return obj.food_servings.count()
    food_count.short_description = 'Foods'
    
    def meal_calories(self, obj):
        nutrition = obj.get_nutrition_totals()
        return f"{nutrition['calories']} kcal"
    meal_calories.short_description = 'Calories'


@admin.register(MealFoodServing)
class MealFoodServingAdmin(admin.ModelAdmin):
    """Admin interface for MealFoodServing model."""
    
    list_display = ('meal', 'food', 'serving_grams', 'serving_calories')
    list_filter = ('food__category', 'created_at')
    search_fields = ('food__name', 'meal__meal_plan__user__username')
    
    def serving_calories(self, obj):
        nutrition = obj.get_nutrition()
        return f"{nutrition['calories']} kcal"
    serving_calories.short_description = 'Calories'


@admin.register(RecognitionHistory)
class RecognitionHistoryAdmin(admin.ModelAdmin):
    """Admin interface for RecognitionHistory model."""
    
    list_display = ('user', 'recognized_food_name', 'confidence_display', 'calories_recorded', 'timestamp')
    list_filter = ('food__category', 'confidence', 'timestamp')
    search_fields = ('user__username', 'recognized_food_name')
    readonly_fields = ('timestamp',)
    
    def confidence_display(self, obj):
        percentage = round(obj.confidence * 100, 1)
        if obj.confidence >= 0.8:
            color = '#51CF66'
        elif obj.confidence >= 0.6:
            color = '#FFD93D'
        else:
            color = '#FF6B6B'
        
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}%</span>',
            color,
            percentage
        )
    confidence_display.short_description = 'Confidence'


@admin.register(NutritionLog)
class NutritionLogAdmin(admin.ModelAdmin):
    """Admin interface for NutritionLog model."""
    
    list_display = ('user', 'date', 'total_calories', 'total_protein', 'calorie_bar')
    list_filter = ('date', 'created_at')
    search_fields = ('user__username',)
    readonly_fields = ('created_at', 'updated_at', 'date')
    
    fieldsets = (
        ('User and Date', {
            'fields': ('user', 'date')
        }),
        ('Nutrition Values', {
            'fields': ('total_calories', 'total_protein', 'total_fat', 'total_carbs')
        }),
        ('Additional Info', {
            'fields': ('water_intake_ml', 'notes'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def calorie_bar(self, obj):
        try:
            target = obj.user.nutrition_profile.daily_calorie_target
            percentage = min(int((obj.total_calories / target) * 100), 100)
            
            return format_html(
                '<div style="width: 100px; height: 20px; background: #f0f0f0; border-radius: 3px; overflow: hidden;">'
                '<div style="width: {}%; height: 100%; background: #51CF66;"></div>'
                '</div> {}%',
                percentage,
                percentage
            )
        except:
            return 'N/A'
    calorie_bar.short_description = 'Daily Goal'


@admin.register(WeightProgress)
class WeightProgressAdmin(admin.ModelAdmin):
    """Admin interface for WeightProgress model."""
    
    list_display = ('user', 'date', 'weight_kg', 'created_at')
    list_filter = ('date', 'created_at')
    search_fields = ('user__username',)
    readonly_fields = ('created_at',)
    
    fieldsets = (
        ('Weight Record', {
            'fields': ('user', 'date', 'weight_kg')
        }),
        ('Additional Info', {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


# Customize admin site
admin.site.site_header = "🥗 Smart Food Manager Admin"
admin.site.site_title = "Food Manager Admin"
admin.site.index_title = "Welcome to Smart Food Management System"

