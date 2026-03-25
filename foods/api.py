"""
REST API ViewSets for Food Management System
Provides endpoints for food recognition, nutrition, meal planning, and user tracking.
"""

import logging
from rest_framework import viewsets, status, permissions, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from .models import (
    Food, FoodImage, UserProfile, MealPlan, MealPlanMeal,
    MealFoodServing, RecognitionHistory, NutritionLog, WeightProgress
)
from .serializers import (
    FoodSerializer, UserProfileSerializer, MealPlanSerializer,
    RecognitionHistorySerializer, NutritionLogSerializer,
    WeightProgressSerializer, FoodImageSerializer
)
from .recognition import get_food_recognition_service
from .nutrition import get_nutrition_service
from .meal_planning import get_meal_planning_engine

logger = logging.getLogger(__name__)


class IsOwnerOrReadOnly(permissions.BasePermission):
    """Permission to check if user owns the resource."""
    
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # For user profiles and logs, check if user is the owner
        if hasattr(obj, 'user'):
            return obj.user == request.user
        
        return request.user.is_staff


class FoodViewSet(viewsets.ModelViewSet):
    """ViewSet for managing Food items."""
    
    queryset = Food.objects.all()
    serializer_class = FoodSerializer
    lookup_field = 'slug'
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description', 'uzbek_name', 'category']
    ordering_fields = ['created_at', 'name', 'calories']
    ordering = ['-created_at']
    
    @action(detail=False, methods=['get'])
    def uzbek_dishes(self, request):
        """Get all Uzbek national dishes."""
        uzbek_foods = Food.objects.filter(is_uzbek_dish=True)
        serializer = self.get_serializer(uzbek_foods, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_category(self, request):
        """Get foods by category."""
        category = request.query_params.get('category', None)
        if category:
            foods = Food.objects.filter(category=category)
        else:
            foods = Food.objects.all()
        
        serializer = self.get_serializer(foods, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def add_to_log(self, request, slug=None):
        """Add food to nutrition log."""
        food = self.get_object()
        portion_grams = request.data.get('portion_grams', 100)
        
        try:
            nutrition_service = get_nutrition_service()
            nutrition_data = {
                'calories': food.get_nutrition_per_serving(portion_grams)['calories'],
                'protein': food.get_nutrition_per_serving(portion_grams)['protein'],
                'fat': food.get_nutrition_per_serving(portion_grams)['fat'],
                'carbohydrates': food.get_nutrition_per_serving(portion_grams)['carbohydrates'],
            }
            
            nutrition_log = nutrition_service.log_nutrition(request.user, nutrition_data)
            
            return Response({
                'success': True,
                'message': f'Added {food.name} to today\'s log',
                'nutrition': nutrition_data,
            })
        except Exception as e:
            logger.error(f"Error adding to log: {e}")
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class FoodRecognitionViewSet(viewsets.ViewSet):
    """ViewSet for food image recognition."""
    
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]
    
    @action(detail=False, methods=['post'])
    def recognize(self, request):
        """
        Recognize food from uploaded image.
        
        Expected POST data:
        - image: image file
        - portion_grams: (optional) portion size in grams
        """
        if 'image' not in request.FILES:
            return Response(
                {'error': 'No image provided'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            image_file = request.FILES['image']
            portion_grams = int(request.data.get('portion_grams', 100))
            
            # Save temporarily
            import tempfile
            import shutil
            
            with tempfile.TemporaryDirectory() as temp_dir:
                temp_path = f"{temp_dir}/{image_file.name}"
                with open(temp_path, 'wb') as f:
                    for chunk in image_file.chunks():
                        f.write(chunk)
                
                # Recognize food
                recognition_service = get_food_recognition_service()
                result = recognition_service.recognize_from_image(temp_path, request.user)
                
                if result.get('success'):
                    # Get food details
                    food_slug = result.get('primary_food')
                    if food_slug:
                        try:
                            food = Food.objects.get(slug=food_slug)
                            
                            # Log recognition
                            recognition = recognition_service.confirm_and_log_recognition(
                                request.user,
                                food_slug,
                                image_file,
                                result.get('confidence', 0.75),
                                portion_grams
                            )
                            
                            return Response({
                                'success': True,
                                'recognized_food': food.name,
                                'confidence': result.get('confidence'),
                                'portion_grams': portion_grams,
                                'nutrition': food.get_nutrition_per_serving(portion_grams),
                                'recognition_id': recognition.id,
                            })
                        except Food.DoesNotExist:
                            pass
                
                # Return candidates if no exact match
                return Response({
                    'success': result.get('success', False),
                    'food_candidates': result.get('food_candidates', []),
                    'confidence': result.get('confidence', 0),
                    'message': result.get('error', 'Could not recognize food'),
                })
        
        except Exception as e:
            logger.error(f"Recognition error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['get'])
    def history(self, request):
        """Get user's recognition history."""
        history = RecognitionHistory.objects.filter(user=request.user)
        serializer = RecognitionHistorySerializer(history, many=True)
        return Response(serializer.data)


class UserProfileViewSet(viewsets.ModelViewSet):
    """ViewSet for user profiles."""
    
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]
    
    def get_queryset(self):
        """Return only the current user's profile."""
        if self.request.user.is_staff:
            return UserProfile.objects.all()
        return UserProfile.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        """Get current user's profile."""
        profile = get_object_or_404(UserProfile, user=request.user)
        serializer = self.get_serializer(profile)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def create_or_update(self, request):
        """Create or update user's nutrition profile."""
        profile, created = UserProfile.objects.get_or_create(user=request.user)
        serializer = self.get_serializer(profile, data=request.data, partial=True)
        
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'created': created,
                'profile': serializer.data,
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def health_metrics(self, request):
        """Get user's health metrics."""
        try:
            profile = request.user.nutrition_profile
            
            return Response({
                'bmi': profile.calculate_bmi(),
                'daily_calorie_needs': profile.calculate_daily_calorie_needs(),
                'macro_targets': profile.calculate_macro_targets(),
                'goal': profile.goal,
                'activity_level': profile.activity_level,
            })
        except UserProfile.DoesNotExist:
            return Response(
                {'error': 'User profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class MealPlanViewSet(viewsets.ModelViewSet):
    """ViewSet for meal plans."""
    
    serializer_class = MealPlanSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]
    
    def get_queryset(self):
        """Return only user's meal plans."""
        if self.request.user.is_staff:
            return MealPlan.objects.all()
        return MealPlan.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['post'])
    def generate_daily(self, request):
        """
        Generate a daily meal plan.
        
        POST data:
        - date: (optional) YYYY-MM-DD format
        - include_uzbek_dishes: (optional) boolean
        """
        try:
            from datetime import datetime
            
            date_str = request.data.get('date', None)
            plan_date = None
            
            if date_str:
                plan_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            
            include_uzbek = request.data.get('include_uzbek_dishes', True)
            
            engine = get_meal_planning_engine()
            meal_plan = engine.generate_daily_plan(request.user, plan_date, include_uzbek)
            
            serializer = self.get_serializer(meal_plan)
            return Response({
                'success': True,
                'meal_plan': serializer.data,
            })
        
        except Exception as e:
            logger.error(f"Error generating daily plan: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=False, methods=['post'])
    def generate_weekly(self, request):
        """Generate a weekly meal plan."""
        try:
            from datetime import datetime
            
            date_str = request.data.get('start_date', None)
            start_date = None
            
            if date_str:
                start_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            
            include_uzbek = request.data.get('include_uzbek_dishes', True)
            
            engine = get_meal_planning_engine()
            meal_plan = engine.generate_weekly_plan(request.user, start_date, include_uzbek)
            
            serializer = self.get_serializer(meal_plan)
            return Response({
                'success': True,
                'meal_plan': serializer.data,
            })
        
        except Exception as e:
            logger.error(f"Error generating weekly plan: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=True, methods=['get'])
    def validate(self, request, pk=None):
        """Validate a meal plan."""
        meal_plan = self.get_object()
        engine = get_meal_planning_engine()
        validation = engine.validate_plan(meal_plan)
        
        return Response({
            'meal_plan_id': meal_plan.id,
            'validation': validation,
        })


class NutritionLogViewSet(viewsets.ModelViewSet):
    """ViewSet for nutrition logs."""
    
    serializer_class = NutritionLogSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]
    
    def get_queryset(self):
        """Return only user's nutrition logs."""
        if self.request.user.is_staff:
            return NutritionLog.objects.all()
        return NutritionLog.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def today(self, request):
        """Get today's nutrition log."""
        from datetime import date
        
        log, created = NutritionLog.objects.get_or_create(
            user=request.user,
            date=date.today()
        )
        
        serializer = self.get_serializer(log)
        return Response({
            'created': created,
            'log': serializer.data,
        })
    
    @action(detail=False, methods=['get'])
    def week_summary(self, request):
        """Get week nutrition summary."""
        from datetime import date, timedelta
        
        end_date = date.today()
        start_date = end_date - timedelta(days=6)
        
        logs = NutritionLog.objects.filter(
            user=request.user,
            date__range=[start_date, end_date]
        ).order_by('date')
        
        serializer = self.get_serializer(logs, many=True)
        
        # Calculate averages
        avg_calories = sum([log.total_calories for log in logs]) / max(len(logs), 1)
        avg_protein = sum([log.total_protein for log in logs]) / max(len(logs), 1)
        
        return Response({
            'logs': serializer.data,
            'averages': {
                'calories': int(avg_calories),
                'protein': round(avg_protein, 1),
            }
        })


class WeightProgressViewSet(viewsets.ModelViewSet):
    """ViewSet for weight tracking."""
    
    serializer_class = WeightProgressSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]
    
    def get_queryset(self):
        """Return only user's weight progress."""
        if self.request.user.is_staff:
            return WeightProgress.objects.all()
        return WeightProgress.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['post'])
    def log_weight(self, request):
        """Log current weight."""
        try:
            weight_kg = float(request.data.get('weight_kg'))
            
            progress = WeightProgress.objects.create(
                user=request.user,
                weight_kg=weight_kg,
                notes=request.data.get('notes', '')
            )
            
            serializer = self.get_serializer(progress)
            return Response({
                'success': True,
                'progress': serializer.data,
            })
        
        except ValueError:
            return Response(
                {'error': 'Invalid weight value'},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=False, methods=['get'])
    def trend(self, request):
        """Get weight trend over time."""
        from datetime import date, timedelta
        
        days = int(request.query_params.get('days', 30))
        start_date = date.today() - timedelta(days=days)
        
        progress = WeightProgress.objects.filter(
            user=request.user,
            date__gte=start_date
        ).order_by('date')
        
        serializer = self.get_serializer(progress, many=True)
        
        # Calculate trend
        if len(progress) >= 2:
            first_weight = progress[0].weight_kg
            last_weight = progress.last().weight_kg
            trend = last_weight - first_weight
        else:
            trend = 0
        
        return Response({
            'data': serializer.data,
            'trend': round(trend, 1),
            'period_days': days,
        })
