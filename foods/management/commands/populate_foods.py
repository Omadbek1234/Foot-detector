"""
Management command to populate database with initial food data
"""

import logging
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from foods.models import Food

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Populate database with initial food data including Uzbek dishes'
    
    # Uzbek dishes data
    UZBEK_DISHES = {
        'Plov': {
            'calories': 380,
            'protein': 12,
            'fat': 18,
            'carbohydrates': 42,
            'fiber': 2,
            'sugar': 1,
            'description': 'Traditional Uzbek rice pilaf with meat, carrots, and spices',
            'serving_size': 150,
        },
        'Osh': {
            'calories': 250,
            'protein': 8,
            'fat': 10,
            'carbohydrates': 35,
            'fiber': 2,
            'sugar': 1,
            'description': 'Thick rice and meat soup',
            'serving_size': 200,
        },
        'Lagman': {
            'calories': 320,
            'protein': 15,
            'fat': 12,
            'carbohydrates': 38,
            'fiber': 2,
            'sugar': 1,
            'description': 'Noodle soup with meat and vegetables',
            'serving_size': 200,
        },
        'Shashlik': {
            'calories': 280,
            'protein': 35,
            'fat': 15,
            'carbohydrates': 2,
            'fiber': 0,
            'sugar': 0,
            'description': 'Marinated meat skewers grilled to perfection',
            'serving_size': 100,
        },
        'Mastava': {
            'calories': 180,
            'protein': 10,
            'fat': 8,
            'carbohydrates': 20,
            'fiber': 3,
            'sugar': 0,
            'description': 'Rich meat and vegetable soup with chickpeas',
            'serving_size': 250,
        },
        'Non': {
            'calories': 280,
            'protein': 8,
            'fat': 3,
            'carbohydrates': 56,
            'fiber': 3,
            'sugar': 1,
            'description': 'Traditional Uzbek bread baked in tandoor',
            'serving_size': 80,
        },
        'Somsa': {
            'calories': 320,
            'protein': 12,
            'fat': 16,
            'carbohydrates': 36,
            'fiber': 1,
            'sugar': 1,
            'description': 'Meat-filled pastry, crispy and delicious',
            'serving_size': 100,
        },
        'Manti': {
            'calories': 300,
            'protein': 16,
            'fat': 14,
            'carbohydrates': 32,
            'fiber': 2,
            'sugar': 0,
            'description': 'Steamed dumplings with meat and onion filling',
            'serving_size': 150,
        },
        'Chuchvara': {
            'calories': 220,
            'protein': 12,
            'fat': 8,
            'carbohydrates': 26,
            'fiber': 1,
            'sugar': 0,
            'description': 'Small meat dumplings in flavorful broth',
            'serving_size': 200,
        },
        'Haleem': {
            'calories': 350,
            'protein': 20,
            'fat': 18,
            'carbohydrates': 28,
            'fiber': 2,
            'sugar': 0,
            'description': 'Slow-cooked grain and meat stew',
            'serving_size': 150,
        },
    }
    
    # Common foods for meal planning
    COMMON_FOODS = {
        'Chicken': {
            'category': 'meat',
            'calories': 165,
            'protein': 31,
            'fat': 3.6,
            'carbohydrates': 0,
            'fiber': 0,
            'sugar': 0,
            'description': 'Cooked chicken breast',
            'serving_size': 100,
        },
        'Rice': {
            'category': 'grain',
            'calories': 130,
            'protein': 2.7,
            'fat': 0.3,
            'carbohydrates': 28,
            'fiber': 0.4,
            'sugar': 0.1,
            'description': 'Cooked white rice',
            'serving_size': 100,
        },
        'Bread': {
            'category': 'grain',
            'calories': 265,
            'protein': 9,
            'fat': 3.3,
            'carbohydrates': 49,
            'fiber': 2.7,
            'sugar': 3.3,
            'description': 'Whole wheat bread',
            'serving_size': 50,
        },
        'Apple': {
            'category': 'fruit',
            'calories': 52,
            'protein': 0.3,
            'fat': 0.2,
            'carbohydrates': 14,
            'fiber': 2.4,
            'sugar': 10,
            'description': 'Fresh apple',
            'serving_size': 100,
        },
        'Milk': {
            'category': 'dairy',
            'calories': 61,
            'protein': 3.2,
            'fat': 3.3,
            'carbohydrates': 4.8,
            'fiber': 0,
            'sugar': 4.8,
            'description': 'Whole milk',
            'serving_size': 100,
        },
        'Egg': {
            'category': 'meat',
            'calories': 155,
            'protein': 13,
            'fat': 11,
            'carbohydrates': 1.1,
            'fiber': 0,
            'sugar': 1.1,
            'description': 'Boiled egg',
            'serving_size': 50,
        },
        'Tomato': {
            'category': 'vegetable',
            'calories': 18,
            'protein': 0.9,
            'fat': 0.2,
            'carbohydrates': 3.9,
            'fiber': 1.2,
            'sugar': 2.2,
            'description': 'Fresh tomato',
            'serving_size': 100,
        },
        'Carrot': {
            'category': 'vegetable',
            'calories': 41,
            'protein': 0.9,
            'fat': 0.2,
            'carbohydrates': 10,
            'fiber': 2.8,
            'sugar': 4.7,
            'description': 'Cooked carrot',
            'serving_size': 100,
        },
        'Beef': {
            'category': 'meat',
            'calories': 250,
            'protein': 26,
            'fat': 15,
            'carbohydrates': 0,
            'fiber': 0,
            'sugar': 0,
            'description': 'Cooked beef',
            'serving_size': 100,
        },
        'Yogurt': {
            'category': 'dairy',
            'calories': 59,
            'protein': 10,
            'fat': 0.4,
            'carbohydrates': 3.3,
            'fiber': 0,
            'sugar': 3.3,
            'description': 'Plain yogurt',
            'serving_size': 100,
        },
        'Potato': {
            'category': 'vegetable',
            'calories': 77,
            'protein': 2,
            'fat': 0.1,
            'carbohydrates': 17,
            'fiber': 2.1,
            'sugar': 0.7,
            'description': 'Boiled potato',
            'serving_size': 100,
        },
        'Onion': {
            'category': 'vegetable',
            'calories': 40,
            'protein': 1.1,
            'fat': 0.1,
            'carbohydrates': 9.3,
            'fiber': 1.7,
            'sugar': 4.2,
            'description': 'Raw onion',
            'serving_size': 100,
        },
        'Fish': {
            'category': 'meat',
            'calories': 206,
            'protein': 22,
            'fat': 12,
            'carbohydrates': 0,
            'fiber': 0,
            'sugar': 0,
            'description': 'Salmon fish',
            'serving_size': 100,
        },
        'Cucumber': {
            'category': 'vegetable',
            'calories': 16,
            'protein': 0.7,
            'fat': 0.1,
            'carbohydrates': 3.6,
            'fiber': 0.5,
            'sugar': 1.7,
            'description': 'Fresh cucumber',
            'serving_size': 100,
        },
        'Banana': {
            'category': 'fruit',
            'calories': 89,
            'protein': 1.1,
            'fat': 0.3,
            'carbohydrates': 23,
            'fiber': 2.6,
            'sugar': 12,
            'description': 'Fresh banana',
            'serving_size': 100,
        },
    }
    
    def handle(self, *args, **options):
        self.stdout.write('Starting database population...')
        
        # Create Uzbek dishes
        self.stdout.write('Creating Uzbek dishes...')
        uzbek_count = 0
        for name, data in self.UZBEK_DISHES.items():
            slug = slugify(name)
            defaults = {
                'name': name,
                'category': 'uzbek_dish',
                'calories': data['calories'],
                'protein': data['protein'],
                'fat': data['fat'],
                'carbohydrates': data['carbohydrates'],
                'fiber': data['fiber'],
                'sugar': data['sugar'],
                'description': data['description'],
                'serving_size': data['serving_size'],
                'is_uzbek_dish': True,
                'uzbek_name': name,
            }
            food, created = Food.objects.get_or_create(
                slug=slug,
                defaults=defaults
            )
            if created:
                uzbek_count += 1
        
        self.stdout.write(f'Created {uzbek_count} new Uzbek dishes')
        
        # Create common foods
        self.stdout.write('Creating common foods...')
        common_count = 0
        for name, data in self.COMMON_FOODS.items():
            slug = slugify(name)
            defaults = {
                'name': name,
                'category': data['category'],
                'calories': data['calories'],
                'protein': data['protein'],
                'fat': data['fat'],
                'carbohydrates': data['carbohydrates'],
                'fiber': data['fiber'],
                'sugar': data['sugar'],
                'description': data['description'],
                'serving_size': data['serving_size'],
            }
            food, created = Food.objects.get_or_create(
                slug=slug,
                defaults=defaults
            )
            if created:
                common_count += 1
        
        self.stdout.write(f'Created {common_count} new common foods')
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully populated database with {uzbek_count + common_count} foods'
            )
        )
