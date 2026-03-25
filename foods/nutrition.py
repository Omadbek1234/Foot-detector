"""
Nutrition Calculation and Database Service
Integrates with USDA FoodData Central API and other nutrition databases
"""

import logging
import requests
import json
from typing import Dict, Optional, List
from django.conf import settings
from .models import Food, NutritionLog
from datetime import date

logger = logging.getLogger(__name__)


class NutritionService:
    """Service for nutrition calculations and lookups."""
    
    # USDA FoodData Central API endpoint
    USDA_API_BASE = 'https://fdc.nal.usda.gov/api/food'
    
    def __init__(self):
        self.usda_api_key = getattr(settings, 'USDA_API_KEY', None)
        self.nutrition_cache = {}
    
    def get_nutrition_data(self, food_name: str) -> Optional[Dict]:
        """
        Get nutrition data for a food item.
        Tries database first, then USDA API.
        
        Args:
            food_name: Name of the food
        
        Returns:
            Dict with nutrition information or None
        """
        # Check internal database first
        food = Food.objects.filter(name__iexact=food_name).first()
        if food and food.calories:
            return {
                'source': 'internal_db',
                'food': food.name,
                'calories_per_100g': food.calories,
                'protein_g': food.protein,
                'fat_g': food.fat,
                'carbohydrates_g': food.carbohydrates,
                'fiber_g': food.fiber,
                'sugar_g': food.sugar,
            }
        
        # Check USDA API
        usda_data = self._get_usda_nutrition(food_name)
        if usda_data:
            return usda_data
        
        # Return None if not found
        return None
    
    def _get_usda_nutrition(self, food_name: str) -> Optional[Dict]:
        """Query USDA FoodData Central API."""
        if not self.usda_api_key:
            logger.warning("USDA_API_KEY not configured")
            return None
        
        try:
            # Search for food
            search_url = f'{self.USDA_API_BASE}/search'
            params = {
                'query': food_name,
                'pageSize': 1,
                'api_key': self.usda_api_key,
            }
            
            response = requests.get(search_url, params=params, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            
            if not data.get('foods'):
                return None
            
            food_data = data['foods'][0]
            fdc_id = food_data['fdcId']
            
            # Get detailed nutrition
            detail_url = f'{self.USDA_API_BASE}/{fdc_id}'
            detail_params = {'api_key': self.usda_api_key}
            
            detail_response = requests.get(detail_url, params=detail_params, timeout=5)
            detail_response.raise_for_status()
            
            detail_data = detail_response.json()
            
            # Extract nutrition info
            nutrients = detail_data.get('foodNutrients', [])
            nutrition_map = self._parse_usda_nutrients(nutrients)
            
            return {
                'source': 'usda_api',
                'food': detail_data.get('description', food_name),
                'calories_per_100g': nutrition_map.get('calories', 0),
                'protein_g': nutrition_map.get('protein', 0),
                'fat_g': nutrition_map.get('fat', 0),
                'carbohydrates_g': nutrition_map.get('carbohydrates', 0),
                'fiber_g': nutrition_map.get('fiber', 0),
                'sugar_g': nutrition_map.get('sugar', 0),
            }
        
        except Exception as e:
            logger.warning(f"USDA API lookup failed: {e}")
            return None
    
    def _parse_usda_nutrients(self, nutrients: List[Dict]) -> Dict:
        """Parse USDA nutrient data."""
        result = {
            'calories': 0,
            'protein': 0,
            'fat': 0,
            'carbohydrates': 0,
            'fiber': 0,
            'sugar': 0,
        }
        
        for nutrient in nutrients:
            nutrient_name = nutrient.get('nutrient', {}).get('name', '').lower()
            value = nutrient.get('value', 0)
            
            if 'energy' in nutrient_name and 'kcal' in nutrient_name:
                result['calories'] = int(value)
            elif nutrient_name.startswith('protein'):
                result['protein'] = value
            elif nutrient_name.startswith('total lipid'):
                result['fat'] = value
            elif nutrient_name.startswith('carbohydrate'):
                result['carbohydrates'] = value
            elif nutrient_name.startswith('fiber'):
                result['fiber'] = value
            elif nutrient_name.startswith('sugars'):
                result['sugar'] = value
        
        return result
    
    def calculate_meal_nutrition(self, meal_foods: List[Dict]) -> Dict:
        """
        Calculate total nutrition for a meal.
        
        Args:
            meal_foods: List of dicts with {'food_slug': str, 'grams': int}
        
        Returns:
            Dict with total nutrition
        """
        totals = {
            'calories': 0,
            'protein': 0,
            'fat': 0,
            'carbohydrates': 0,
            'fiber': 0,
        }
        
        for item in meal_foods:
            try:
                food = Food.objects.get(slug=item['food_slug'])
                grams = item.get('grams', 100)
                nutrition = food.get_nutrition_per_serving(grams)
                
                for key in totals:
                    totals[key] += nutrition.get(key, 0)
            
            except Food.DoesNotExist:
                logger.warning(f"Food {item['food_slug']} not found")
                continue
        
        return totals
    
    def log_nutrition(self, user, nutrition_data: Dict, date_: date = None) -> NutritionLog:
        """
        Log nutrition for a user on a specific date.
        
        Args:
            user: Django user
            nutrition_data: Dict with nutrition totals
            date_: Date to log (default: today)
        
        Returns:
            NutritionLog object
        """
        if date_ is None:
            date_ = date.today()
        
        log, created = NutritionLog.objects.get_or_create(
            user=user,
            date=date_,
            defaults={
                'total_calories': nutrition_data.get('calories', 0),
                'total_protein': nutrition_data.get('protein', 0),
                'total_fat': nutrition_data.get('fat', 0),
                'total_carbs': nutrition_data.get('carbohydrates', 0),
            }
        )
        
        if not created:
            # Update existing log
            log.total_calories = nutrition_data.get('calories', 0)
            log.total_protein = nutrition_data.get('protein', 0)
            log.total_fat = nutrition_data.get('fat', 0)
            log.total_carbs = nutrition_data.get('carbohydrates', 0)
            log.save()
        
        return log
    
    def validate_calories(self, calorie_target: int, logged_calories: int) -> Dict:
        """
        Validate logged calories against target.
        
        Returns:
            Dict with validation results
        """
        if calorie_target == 0:
            return {'valid': False, 'message': 'Target calories not set'}
        
        difference = logged_calories - calorie_target
        percentage = (logged_calories / calorie_target) * 100
        
        return {
            'valid': True,
            'target': calorie_target,
            'logged': logged_calories,
            'difference': difference,
            'percentage': round(percentage, 1),
            'under_target': difference < 0,
            'over_target': difference > 0,
            'within_range': abs(difference) <= 100,  # ±100 calories is acceptable
        }


def get_nutrition_service() -> NutritionService:
    """Get nutrition service instance."""
    return NutritionService()
