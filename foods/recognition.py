"""
Universal Food Recognition Service
Handles image-based food detection using multiple methods:
- YOLOv8 for local detection
- OpenAI Vision API for complex images
- Fallback to database similarity matching
"""

import logging
import base64
import json
from typing import Dict, List, Tuple, Optional
from django.conf import settings
from django.core.files.base import ContentFile
from .models import Food, RecognitionHistory
from datetime import datetime

logger = logging.getLogger(__name__)


class FoodRecognitionService:
    """Service for universal food image recognition."""
    
    def __init__(self):
        self.min_confidence = 0.6
        self.model = None
        self.load_model()
    
    def load_model(self):
        """Load YOLOv8 model for food detection."""
        try:
            from ultralytics import YOLO
            # Using a pretrained YOLOv8n model
            # For best results, fine-tune on food dataset
            self.model = YOLO('yolov8n.pt')
            logger.info("YOLOv8 model loaded successfully")
        except Exception as e:
            logger.warning(f"Failed to load YOLOv8 model: {e}")
            self.model = None
    
    def recognize_from_image(self, image_path: str, user=None) -> Dict:
        """
        Recognize food from image file.
        
        Args:
            image_path: Path to image file
            user: Django user object (for logging)
        
        Returns:
            Dict with recognition results
        """
        try:
            # Try YOLOv8 detection first
            results = self._detect_with_yolo(image_path)
            if results:
                return results
            
            # Fallback to OpenAI Vision
            results = self._detect_with_openai_vision(image_path)
            if results:
                return results
            
            # Last resort: database fuzzy matching
            results = self._match_from_database(image_path)
            return results
            
        except Exception as e:
            logger.error(f"Error in food recognition: {e}")
            return {
                'success': False,
                'error': str(e),
                'method': 'recognition_failed'
            }
    
    def _detect_with_yolo(self, image_path: str) -> Optional[Dict]:
        """Detect objects using YOLOv8."""
        if not self.model:
            return None
        
        try:
            # Run inference
            results = self.model.predict(image_path, conf=self.min_confidence)
            
            if not results or len(results) == 0:
                return None
            
            result = results[0]
            
            if len(result.boxes) == 0:
                return None
            
            # Get highest confidence detection
            detections = []
            for box in result.boxes:
                confidence = float(box.conf[0])
                class_id = int(box.cls[0])
                detections.append({
                    'confidence': confidence,
                    'class_id': class_id,
                })
            
            detections.sort(key=lambda x: x['confidence'], reverse=True)
            top_detection = detections[0]
            
            # Map to food names (would need custom training for food precision)
            food_names = self._get_food_alternatives(top_detection)
            
            return {
                'success': True,
                'method': 'yolov8',
                'food_candidates': food_names,
                'confidence': top_detection['confidence'],
                'primary_food': food_names[0] if food_names else None,
            }
        
        except Exception as e:
            logger.warning(f"YOLOv8 detection failed: {e}")
            return None
    
    def _detect_with_openai_vision(self, image_path: str) -> Optional[Dict]:
        """Detect food using OpenAI Vision API."""
        try:
            api_key = settings.OPENAI_API_KEY
            if not api_key:
                return None
            
            import requests
            from pathlib import Path
            
            # Read and encode image
            with open(image_path, 'rb') as image_file:
                image_data = base64.standard_b64encode(image_file.read()).decode('utf-8')
            
            # Determine media type
            suffix = Path(image_path).suffix.lower()
            media_type_map = {
                '.jpg': 'image/jpeg',
                '.jpeg': 'image/jpeg',
                '.png': 'image/png',
                '.gif': 'image/gif',
                '.webp': 'image/webp',
            }
            media_type = media_type_map.get(suffix, 'image/jpeg')
            
            # Call OpenAI Vision API
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {api_key}',
            }
            
            payload = {
                'model': 'gpt-4-vision-preview',
                'messages': [
                    {
                        'role': 'user',
                        'content': [
                            {
                                'type': 'image_url',
                                'image_url': {
                                    'url': f'data:{media_type};base64,{image_data}',
                                },
                            },
                            {
                                'type': 'text',
                                'text': '''Analyze this food image and provide:
1. Main food item name
2. Alternative names if applicable
3. Approximate portion size
4. Main ingredients visible
Respond in JSON format:
{
    "main_food": "name",
    "alternatives": ["alt1", "alt2"],
    "portion_grams": 100,
    "visible_ingredients": ["ing1", "ing2"]
}'''
                            }
                        ]
                    }
                ],
                'max_tokens': 500,
            }
            
            response = requests.post('https://api.openai.com/v1/messages', headers=headers, json=payload)
            
            if response.status_code != 200:
                logger.warning(f"OpenAI API error: {response.text}")
                return None
            
            data = response.json()
            content = data['content'][0]['text']
            
            # Parse JSON response
            json_start = content.find('{')
            json_end = content.rfind('}') + 1
            if json_start != -1 and json_end > json_start:
                food_data = json.loads(content[json_start:json_end])
            else:
                return None
            
            # Try to find foods in database
            candidates = [food_data.get('main_food')] + food_data.get('alternatives', [])
            food_candidates = self._find_foods_in_database(candidates)
            
            return {
                'success': True,
                'method': 'openai_vision',
                'food_candidates': food_candidates,
                'confidence': 0.85,  # OpenAI Vision is generally reliable
                'primary_food': food_candidates[0] if food_candidates else None,
                'visible_ingredients': food_data.get('visible_ingredients', []),
                'portion_grams': food_data.get('portion_grams', 100),
            }
        
        except Exception as e:
            logger.warning(f"OpenAI Vision detection failed: {e}")
            return None
    
    def _match_from_database(self, image_path: str) -> Dict:
        """Fallback to database similarity matching."""
        try:
            # Get all food images from dataset
            from difflib import SequenceMatcher
            
            # For now, return generic result
            # In production, could use image hashing or embedding similarity
            
            return {
                'success': False,
                'method': 'database_fallback',
                'message': 'Could not recognize food with high confidence',
                'food_candidates': [],
            }
        
        except Exception as e:
            logger.error(f"Database matching failed: {e}")
            return {
                'success': False,
                'method': 'database_fallback',
                'error': str(e),
            }
    
    def _get_food_alternatives(self, detection: Dict) -> List[str]:
        """
        Get possible food names for a detection.
        Map YOLOv8 detections to food names in database.
        """
        # This would map class_id to food categories
        # For now, return empty list - needs model training on food dataset
        return []
    
    def _find_foods_in_database(self, food_names: List[str]) -> List[str]:
        """
        Find food names in database using fuzzy matching.
        
        Args:
            food_names: List of food name candidates
        
        Returns:
            List of matching food name slugs from database
        """
        from django.db.models import Q
        from difflib import SequenceMatcher
        
        results = []
        
        for name in food_names:
            if not name:
                continue
            
            # Case-insensitive database search
            foods = Food.objects.filter(
                Q(name__icontains=name) | 
                Q(uzbek_name__icontains=name) |
                Q(slug__icontains=name.lower())
            )
            
            if foods.exists():
                results.extend([food.slug for food in foods])
            else:
                # Fuzzy match with existing foods
                all_foods = Food.objects.all()
                best_match = None
                best_ratio = 0.6
                
                for food in all_foods:
                    ratio = SequenceMatcher(None, name.lower(), food.name.lower()).ratio()
                    if ratio > best_ratio:
                        best_match = food
                        best_ratio = ratio
                
                if best_match:
                    results.append(best_match.slug)
        
        return list(set(results))  # Remove duplicates
    
    def confirm_and_log_recognition(
        self,
        user,
        food_slug: str,
        image_file,
        confidence: float,
        portion_grams: int = 100,
    ) -> RecognitionHistory:
        """
        Confirm recognition and log it to history.
        
        Args:
            user: Django user
            food_slug: Slug of recognized food
            image_file: Uploaded image file
            confidence: Confidence score (0-1)
            portion_grams: Portion size in grams
        
        Returns:
            RecognitionHistory object
        """
        try:
            food = Food.objects.get(slug=food_slug)
            
            # Calculate calories
            nutrition = food.get_nutrition_per_serving(portion_grams)
            calories = nutrition['calories']
            
            # Save to history
            recognition = RecognitionHistory.objects.create(
                user=user,
                food=food,
                uploaded_image=image_file,
                recognized_food_name=food.name,
                confidence=confidence,
                portion_grams=portion_grams,
                calories_recorded=calories,
            )
            
            logger.info(f"Food recognition logged: {user.username} - {food.name}")
            return recognition
        
        except Food.DoesNotExist:
            logger.error(f"Food with slug {food_slug} not found")
            raise
        except Exception as e:
            logger.error(f"Error logging recognition: {e}")
            raise


# Global service instance
_recognition_service = None


def get_food_recognition_service() -> FoodRecognitionService:
    """Get or create food recognition service."""
    global _recognition_service
    if _recognition_service is None:
        _recognition_service = FoodRecognitionService()
    return _recognition_service
