"""
AI Service for food-related tasks.
Handles ingredient completion using LLM APIs.
"""

import json
import logging
from django.conf import settings

logger = logging.getLogger(__name__)


def complete_ingredients(food_name, partial_ingredients=None, food_description=None):
    """
    Use LLM (Groq or OpenAI) to complete and validate ingredients.
    
    Args:
        food_name (str): Name of the food
        partial_ingredients (list, optional): Partially provided ingredients
        food_description (str, optional): Description of the food
    
    Returns:
        dict: Structured ingredient data with name, quantity, unit, nutrition
    """
    try:
        # Try using Groq for faster free inference
        ingredients = _complete_ingredients_groq(
            food_name, partial_ingredients, food_description
        )
        if ingredients:
            return ingredients
    except Exception as e:
        logger.warning(f"Groq API failed: {e}. Returning template format.")
    
    # Return template format if APIs fail
    return _generate_template_ingredients(food_name, partial_ingredients)


def _complete_ingredients_groq(food_name, partial_ingredients=None, food_description=None):
    """
    Complete ingredients using Groq API (free, fast inference).
    """
    try:
        from groq import Groq
        
        api_key = getattr(settings, 'GROQ_API_KEY', None)
        if not api_key:
            logger.warning("GROQ_API_KEY not configured")
            return None
        
        client = Groq(api_key=api_key)
        
        # Build prompt
        prompt = _build_ingredient_prompt(
            food_name, partial_ingredients, food_description
        )
        
        message = client.messages.create(
            model="mixtral-8x7b-32768",  # Free fast model
            max_tokens=1024,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )
        
        response_text = message.content[0].text
        
        # Parse JSON from response
        ingredients_data = _parse_ingredients_json(response_text)
        return ingredients_data
        
    except ImportError:
        logger.warning("Groq library not installed")
        return None
    except Exception as e:
        logger.error(f"Error in Groq ingredient completion: {e}")
        return None


def _build_ingredient_prompt(food_name, partial_ingredients=None, food_description=None):
    """Build the prompt for ingredient completion."""
    
    prompt = f"""You are a food nutritionist AI assistant. Complete the ingredient list for '{food_name}'.

Task: Provide a comprehensive ingredient list in JSON format with the following structure:
{{
    "name": "Food Name",
    "ingredients": [
        {{
            "name": "ingredient name",
            "quantity": 100,
            "unit": "g",
            "calories_per_unit": 0.5
        }}
    ],
    "nutrition_per_100g": {{
        "calories": 50,
        "protein": 2.5,
        "fat": 0.5,
        "carbohydrates": 10,
        "fiber": 2
    }},
    "category": "vegetable/fruit/meat/dairy/grain/other",
    "preparation": "Basic preparation method"
}}

"""
    
    if partial_ingredients:
        prompt += f"User already provided these ingredients: {', '.join(partial_ingredients)}\n"
    
    if food_description:
        prompt += f"Food description: {food_description}\n"
    
    prompt += """
Use common food composition databases (USDA, etc.) for accuracy.
Include at least 5-15 main ingredients typical for this food.
Return ONLY valid JSON, no extra text."""
    
    return prompt


def _parse_ingredients_json(response_text):
    """Extract JSON from response text."""
    try:
        # Find JSON in response
        start_idx = response_text.find('{')
        end_idx = response_text.rfind('}') + 1
        
        if start_idx == -1 or end_idx == 0:
            return None
        
        json_str = response_text[start_idx:end_idx]
        data = json.loads(json_str)
        
        return data
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse ingredients JSON: {e}")
        return None


def _generate_template_ingredients(food_name, partial_ingredients=None):
    """
    Generate a template ingredient structure if APIs fail.
    User can edit this manually.
    """
    template_ingredients = []
    
    if partial_ingredients:
        for ingredient in partial_ingredients:
            template_ingredients.append({
                "name": ingredient,
                "quantity": 100,
                "unit": "g",
                "calories_per_unit": 1.0
            })
    
    # Add empty slots for common ingredients
    common_count = max(0, 5 - len(template_ingredients))
    for i in range(common_count):
        template_ingredients.append({
            "name": "",
            "quantity": 100,
            "unit": "g",
            "calories_per_unit": 0.0
        })
    
    return {
        "name": food_name,
        "ingredients": template_ingredients,
        "nutrition_per_100g": {
            "calories": 0,
            "protein": 0,
            "fat": 0,
            "carbohydrates": 0,
            "fiber": 0
        },
        "category": "other",
        "preparation": ""
    }


def suggest_food_name(image_description):
    """
    Suggest a food name based on image description.
    Used when image recognition is uncertain.
    """
    try:
        from groq import Groq
        
        api_key = getattr(settings, 'GROQ_API_KEY', None)
        if not api_key:
            return None
        
        client = Groq(api_key=api_key)
        
        message = client.messages.create(
            model="mixtral-8x7b-32768",
            max_tokens=100,
            messages=[
                {
                    "role": "user",
                    "content": f"""Based on this image description: "{image_description}"
                    
Suggest the most likely food name in ONE word or short phrase only.
Answer format: "food_name" (no quotes in actual response)"""
                }
            ]
        )
        
        food_name = message.content[0].text.strip().strip('"')
        return food_name
        
    except Exception as e:
        logger.error(f"Error suggesting food name: {e}")
        return None


def validate_ingredients_json(ingredients_dict):
    """
    Validate that ingredients data has required structure.
    
    Returns:
        tuple: (is_valid, error_message)
    """
    required_keys = ['name', 'ingredients', 'nutrition_per_100g']
    
    if not isinstance(ingredients_dict, dict):
        return False, "Ingredients must be a dictionary"
    
    for key in required_keys:
        if key not in ingredients_dict:
            return False, f"Missing required key: {key}"
    
    if not isinstance(ingredients_dict['ingredients'], list):
        return False, "Ingredients must be a list"
    
    if not isinstance(ingredients_dict['nutrition_per_100g'], dict):
        return False, "Nutrition data must be a dictionary"
    
    return True, ""
