"""
Intelligent Meal Planning Engine
Generates personalized meal plans based on user goals, preferences, and dietary needs.
Includes support for Uzbek national dishes.
"""

import logging
import random
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta, date
from django.db.models import Q
from django.contrib.auth.models import User
from .models import (
    Food, MealPlan, MealPlanMeal, MealFoodServing, UserProfile
)

logger = logging.getLogger(__name__)


class MealPlannngEngine:
    """Engine for generating intelligent meal plans."""
    
    # Uzbek dishes database
    UZBEK_DISHES = {
        'Plov': {
            'category': 'uzbek_dish',
            'calories': 380,  # per 100g
            'protein': 12,
            'fat': 18,
            'carbohydrates': 42,
            'description': 'Rice dish with meat, carrots, and spices',
            'ingredients': ['rice', 'meat', 'carrots', 'onions', 'oil', 'spices'],
        },
        'Osh': {
            'category': 'uzbek_dish',
            'calories': 250,
            'protein': 8,
            'fat': 10,
            'carbohydrates': 35,
            'description': 'Thick rice and meat soup',
            'ingredients': ['rice', 'meat', 'broth', 'vegetables'],
        },
        'Lagman': {
            'category': 'uzbek_dish',
            'calories': 320,
            'protein': 15,
            'fat': 12,
            'carbohydrates': 38,
            'description': 'Noodle soup with meat and vegetables',
            'ingredients': ['noodles', 'meat', 'vegetables', 'broth'],
        },
        'Shashlik': {
            'category': 'uzbek_dish',
            'calories': 280,
            'protein': 35,
            'fat': 15,
            'carbohydrates': 2,
            'description': 'Marinated meat skewers',
            'ingredients': ['meat', 'onions', 'spices'],
        },
        'Mastava': {
            'category': 'uzbek_dish',
            'calories': 180,
            'protein': 10,
            'fat': 8,
            'carbohydrates': 20,
            'description': 'Rich meat and vegetable soup',
            'ingredients': ['meat', 'potatoes', 'chickpeas', 'vegetables'],
        },
        'Non': {
            'category': 'uzbek_dish',
            'calories': 280,
            'protein': 8,
            'fat': 3,
            'carbohydrates': 56,
            'description': 'Traditional Uzbek bread',
            'ingredients': ['flour', 'water', 'salt', 'seeds'],
        },
        'Somsa': {
            'category': 'uzbek_dish',
            'calories': 320,
            'protein': 12,
            'fat': 16,
            'carbohydrates': 36,
            'description': 'Meat-filled pastry',
            'ingredients': ['flour', 'meat', 'onions', 'spices'],
        },
        'Manti': {
            'category': 'uzbek_dish',
            'calories': 300,
            'protein': 16,
            'fat': 14,
            'carbohydrates': 32,
            'description': 'Steamed dumplings with meat filling',
            'ingredients': ['flour', 'meat', 'onions'],
        },
        'Chuchvara': {
            'category': 'uzbek_dish',
            'calories': 220,
            'protein': 12,
            'fat': 8,
            'carbohydrates': 26,
            'description': 'Small meat dumplings in soup',
            'ingredients': ['flour', 'meat', 'broth'],
        },
        'Haleem': {
            'category': 'uzbek_dish',
            'calories': 350,
            'protein': 20,
            'fat': 18,
            'carbohydrates': 28,
            'description': 'Slow-cooked grain and meat dish',
            'ingredients': ['wheat', 'meat', 'broth'],
        },
    }
    
    # Meal templates for balance
    MEAL_TEMPLATES = {
        'breakfast': {
            'calorie_target': 0.25,  # 25% of daily
            'meal_type': 'breakfast',
            'suggested_foods': ['eggs', 'cereal', 'bread', 'milk', 'fruit'],
        },
        'lunch': {
            'calorie_target': 0.40,  # 40% of daily
            'meal_type': 'lunch',
            'suggested_foods': ['meat', 'rice', 'vegetables', 'soup'],
        },
        'dinner': {
            'calorie_target': 0.30,  # 30% of daily
            'meal_type': 'dinner',
            'suggested_foods': ['meat', 'vegetables', 'grain'],
        },
        'snack': {
            'calorie_target': 0.05,  # 5% of daily
            'meal_type': 'snack',
            'suggested_foods': ['fruit', 'yogurt', 'nuts'],
        },
    }
    
    def __init__(self):
        self.ensure_uzbek_foods()
    
    def ensure_uzbek_foods(self):
        """Ensure all Uzbek dishes exist in database."""
        for dish_name, dish_data in self.UZBEK_DISHES.items():
            try:
                Food.objects.get_or_create(
                    name=dish_name,
                    defaults={
                        'category': dish_data['category'],
                        'calories': dish_data['calories'],
                        'protein': dish_data['protein'],
                        'fat': dish_data['fat'],
                        'carbohydrates': dish_data['carbohydrates'],
                        'description': dish_data['description'],
                        'is_uzbek_dish': True,
                        'uzbek_name': dish_name,
                        'ingredients': {'items': dish_data['ingredients']},
                    }
                )
            except Exception as e:
                logger.warning(f"Could not create Uzbek dish {dish_name}: {e}")
    
    def generate_daily_plan(
        self,
        user: User,
        plan_date: date = None,
        include_uzbek_dishes: bool = True,
    ) -> MealPlan:
        """
        Generate a personalized daily meal plan for a user.
        
        Args:
            user: Django user
            plan_date: Date for plan (default: today)
            include_uzbek_dishes: Include Uzbek dishes in meals
        
        Returns:
            MealPlan object
        """
        if plan_date is None:
            plan_date = date.today()
        
        try:
            profile = user.nutrition_profile
        except UserProfile.DoesNotExist:
            logger.error(f"User {user.username} has no nutrition profile")
            raise
        
        # Calculate daily targets
        daily_calories = profile.daily_calorie_target
        macro_targets = profile.calculate_macro_targets()
        
        # Create meal plan
        meal_plan = MealPlan.objects.create(
            user=user,
            plan_type='daily',
            date_start=plan_date,
            date_end=plan_date,
            total_calories=daily_calories,
            target_protein=macro_targets['protein'],
            target_fat=macro_targets['fat'],
            target_carbs=macro_targets['carbohydrates'],
            generated_by_ai=True,
            notes=f"Auto-generated plan for {user.username} on {plan_date}",
        )
        
        # Generate meals for the day
        meal_types = ['breakfast', 'lunch', 'dinner']
        
        for meal_type in meal_types:
            template = self.MEAL_TEMPLATES[meal_type]
            meal_calories = int(daily_calories * template['calorie_target'])
            
            # Create meal
            meal_plan_meal = MealPlanMeal.objects.create(
                meal_plan=meal_plan,
                meal_type=meal_type,
                date=plan_date,
            )
            
            # Add foods to meal
            self._populate_meal_foods(
                meal_plan_meal,
                meal_calories,
                include_uzbek_dishes=include_uzbek_dishes,
                user_profile=profile,
            )
        
        logger.info(f"Generated daily meal plan for {user.username} on {plan_date}")
        return meal_plan
    
    def generate_weekly_plan(
        self,
        user: User,
        start_date: date = None,
        include_uzbek_dishes: bool = True,
    ) -> MealPlan:
        """Generate a weekly meal plan."""
        if start_date is None:
            start_date = date.today()
        
        end_date = start_date + timedelta(days=6)
        
        try:
            profile = user.nutrition_profile
        except UserProfile.DoesNotExist:
            logger.error(f"User {user.username} has no nutrition profile")
            raise
        
        # Calculate weekly targets
        daily_calories = profile.daily_calorie_target
        macro_targets = profile.calculate_macro_targets()
        
        meal_plan = MealPlan.objects.create(
            user=user,
            plan_type='weekly',
            date_start=start_date,
            date_end=end_date,
            total_calories=daily_calories * 7,
            target_protein=macro_targets['protein'] * 7,
            target_fat=macro_targets['fat'] * 7,
            target_carbs=macro_targets['carbohydrates'] * 7,
            generated_by_ai=True,
            notes=f"Weekly plan for {user.username}",
        )
        
        # Generate meals for each day
        for day_offset in range(7):
            current_date = start_date + timedelta(days=day_offset)
            day_of_week = current_date.weekday()
            
            meal_types = ['breakfast', 'lunch', 'dinner']
            
            for meal_type in meal_types:
                template = self.MEAL_TEMPLATES[meal_type]
                meal_calories = int(daily_calories * template['calorie_target'])
                
                meal_plan_meal = MealPlanMeal.objects.create(
                    meal_plan=meal_plan,
                    meal_type=meal_type,
                    day_of_week=day_of_week,
                    date=current_date,
                )
                
                self._populate_meal_foods(
                    meal_plan_meal,
                    meal_calories,
                    include_uzbek_dishes=include_uzbek_dishes,
                    user_profile=profile,
                )
        
        logger.info(f"Generated weekly meal plan for {user.username}")
        return meal_plan
    
    def _populate_meal_foods(
        self,
        meal: MealPlanMeal,
        target_calories: int,
        include_uzbek_dishes: bool = True,
        user_profile: UserProfile = None,
    ):
        """Populate a meal with appropriate foods."""
        
        # Get food candidates
        candidates = self._get_food_candidates(
            meal.meal_type,
            include_uzbek_dishes=include_uzbek_dishes,
            user_profile=user_profile,
        )
        
        if not candidates:
            logger.warning(f"No food candidates for {meal.meal_type}")
            return
        
        # Select foods to reach target calories
        selected_foods = self._select_foods_for_calories(candidates, target_calories)
        
        # Add to meal
        for order, (food, serving_grams) in enumerate(selected_foods):
            MealFoodServing.objects.create(
                meal=meal,
                food=food,
                serving_grams=serving_grams,
                order=order,
            )
    
    def _get_food_candidates(
        self,
        meal_type: str,
        include_uzbek_dishes: bool = True,
        user_profile: UserProfile = None,
    ) -> List[Food]:
        """Get candidate foods for a meal type."""
        
        if meal_type == 'breakfast':
            query = Q(category__in=['grain', 'dairy', 'fruit'])
        elif meal_type == 'lunch':
            query = Q(category__in=['meat', 'grain', 'vegetable', 'uzbek_dish'])
        elif meal_type == 'dinner':
            query = Q(category__in=['meat', 'vegetable', 'uzbek_dish'])
        else:  # snack
            query = Q(category__in=['fruit', 'dairy', 'grain'])
        
        foods = Food.objects.filter(query, is_approved=True)
        
        # Filter by dietary restrictions if profile provided
        if user_profile and user_profile.dietary_restrictions:
            # Remove restricted foods (would need additional logic)
            pass
        
        return list(foods)
    
    def _select_foods_for_calories(
        self,
        foods: List[Food],
        target_calories: int,
    ) -> List[Tuple[Food, int]]:
        """
        Select foods and portions to reach target calories.
        
        Returns:
            List of tuples (Food, serving_grams)
        """
        if not foods:
            return []
        
        selected = []
        remaining_calories = target_calories
        
        # Select 2-3 foods
        num_foods = random.randint(2, min(3, len(foods)))
        chosen_foods = random.sample(foods, num_foods)
        
        for i, food in enumerate(chosen_foods):
            if remaining_calories <= 0:
                break
            
            if food.calories is None or food.calories == 0:
                continue
            
            # Calculate serving size
            if i == len(chosen_foods) - 1:
                # Last food gets remaining calories
                serving_calories = remaining_calories
            else:
                # Distribute calories among foods
                serving_calories = int(remaining_calories / (len(chosen_foods) - i))
            
            serving_grams = int((serving_calories / food.calories) * 100)
            serving_grams = max(50, min(serving_grams, 300))  # 50-300g range
            
            selected.append((food, serving_grams))
            remaining_calories -= int((serving_grams / 100) * food.calories)
        
        return selected
    
    def validate_plan(self, meal_plan: MealPlan) -> Dict:
        """Validate a meal plan meets targets."""
        
        nutrition = meal_plan.get_total_nutrition()
        
        validation = {
            'is_valid': True,
            'calories': {
                'target': meal_plan.total_calories,
                'actual': nutrition['calories'],
                'difference': nutrition['calories'] - meal_plan.total_calories,
            },
            'protein': {
                'target': meal_plan.target_protein,
                'actual': nutrition.get('protein', 0),
            },
            'fat': {
                'target': meal_plan.target_fat,
                'actual': nutrition.get('fat', 0),
            },
            'carbs': {
                'target': meal_plan.target_carbs,
                'actual': nutrition.get('carbohydrates', 0),
            },
        }
        
        # Check if within acceptable range (±10%)
        calorie_diff = abs(validation['calories']['difference'])
        max_allowed = meal_plan.total_calories * 0.1
        
        if calorie_diff > max_allowed:
            validation['is_valid'] = False
        
        return validation


def get_meal_planning_engine() -> MealPlannngEngine:
    """Get meal planning engine instance."""
    return MealPlannngEngine()
