import os
import logging
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from django.contrib import messages
from django.utils.text import slugify

from .models import Food, FoodImage
from .forms import FoodSearchForm, FoodForm, QuickAddFoodForm
from .utils import (
    normalize_food_name,
    create_dataset_folder,
    download_food_images_bing,
    get_food_images_from_dataset,
    get_dataset_size,
    delete_food_dataset,
)
from .ai_service import complete_ingredients, suggest_food_name
# get_food_model imported lazily to avoid tensorflow dependency
from .image_search import get_image_search_service

logger = logging.getLogger(__name__)


def index(request):
    """
    Homepage - search interface.
    User enters food name and system checks if it exists.
    """
    form = FoodSearchForm()
    return render(request, 'foods/index.html', {'form': form})


def search_food(request):
    """
    Search for food by name (case-insensitive).
    CORE LOGIC:
    - If food EXISTS → show food info and images
    - If food DOES NOT EXIST → show "Add Food" button
    """
    if request.method == 'POST':
        form = FoodSearchForm(request.POST)
        if form.is_valid():
            food_name = form.cleaned_data['food_name'].strip()
            
            # Normalize the name for searching
            normalized_name = normalize_food_name(food_name)
            
            # Case-insensitive search
            food = Food.objects.filter(
                Q(name__iexact=food_name) | Q(slug=normalized_name.replace(' ', '-'))
            ).first()
            
            if food:
                # Food EXISTS - redirect to detail page
                messages.success(request, f"Found: {food.name}")
                return redirect('food_detail', slug=food.slug)
            else:
                # Food DOES NOT EXIST - show add food page
                messages.info(request, f"'{food_name}' not found in database.")
                return redirect(f'/add-food/?food_name={food_name}')
    else:
        form = FoodSearchForm()
    
    return render(request, 'foods/index.html', {'form': form})


def food_detail(request, slug):
    """
    Display food details and images.
    Shows existing food information and images from dataset.
    """
    food = get_object_or_404(Food, slug=slug)
    
    # Get images from database
    food_images = food.get_images()
    
    # Get images from dataset folder (for display)
    dataset_images = get_food_images_from_dataset(food.slug)
    dataset_size = get_dataset_size(food.slug)
    
    context = {
        'food': food,
        'food_images': food_images,
        'dataset_images': dataset_images,
        'dataset_size': dataset_size,
        'image_count': food.get_images_count(),
    }
    
    return render(request, 'foods/food_detail.html', context)


def add_food(request):
    """
    Add a new food to the database.
    CORE LOGIC:
    1. User sees "Add Food" button
    2. On click, shows form to confirm addition
    3. When confirmed:
       - Creates food in database
       - Optionally downloads images from Google/Bing
       - Creates dataset folder
    """
    food_name = request.GET.get('food_name', '')
    
    if request.method == 'POST':
        form = QuickAddFoodForm(request.POST)
        if form.is_valid():
            food_name = form.cleaned_data['food_name'].strip()
            download_images = form.cleaned_data.get('download_images', True)
            
            # Normalize and check if already exists
            normalized_name = normalize_food_name(food_name)
            
            if Food.objects.filter(
                Q(name__iexact=food_name) | Q(slug=normalized_name.replace(' ', '-'))
            ).exists():
                messages.warning(request, "This food already exists!")
                return redirect('food_detail', slug=normalized_name.replace(' ', '-'))
            
            # Create food in database
            food = Food.objects.create(
                name=food_name,
                slug=normalized_name.replace(' ', '-'),
            )
            
            messages.success(request, f"Food '{food_name}' added successfully!")
            
            # Download images if requested
            if download_images:
                return redirect('download_images', slug=food.slug)
            else:
                return redirect('food_detail', slug=food.slug)
    else:
        initial_data = {'food_name': food_name}
        form = QuickAddFoodForm(initial=initial_data)
    
    context = {
        'form': form,
        'food_name': food_name,
    }
    
    return render(request, 'foods/add_food.html', context)


def download_images(request, slug):
    """
    Download images for a food from Bing Images.
    Shows progress feedback to the user.
    """
    food = get_object_or_404(Food, slug=slug)
    
    if request.method == 'POST':
        # Start image download
        logger.info(f"Starting image download for food: {food.name}")
        
        # Download images using bing-image-downloader
        download_result = download_food_images_bing(
            food_name=food.name,
            food_slug=food.slug,
            max_images=20,  # Download 20 images
        )
        
        # Update food record with dataset path
        dataset_path = os.path.join(food.get_dataset_folder())
        food.dataset_path = dataset_path
        food.image_count = download_result['downloaded_count']
        food.save()
        
        # Save image records to database
        existing_images = FoodImage.objects.filter(food=food).values_list('filename', flat=True)
        
        for filename in download_result['image_files']:
            if filename not in existing_images:
                image_path = os.path.join(dataset_path, filename)
                try:
                    file_size = os.path.getsize(image_path)
                    FoodImage.objects.create(
                        food=food,
                        image_path=image_path,
                        filename=filename,
                        file_size=file_size,
                    )
                except Exception as e:
                    logger.error(f"Error creating FoodImage record: {str(e)}")
        
        # Prepare success message
        success_msg = f"Downloaded {download_result['downloaded_count']} images for {food.name}"
        if download_result['failed_count'] > 0:
            success_msg += f" ({download_result['failed_count']} failed)"
        
        messages.success(request, success_msg)
        
        if download_result.get('errors'):
            for error in download_result['errors']:
                messages.warning(request, error)
        
        return redirect('food_detail', slug=food.slug)
    
    # GET request - show confirmation page
    context = {
        'food': food,
    }
    
    return render(request, 'foods/download_images.html', context)


def edit_food(request, slug):
    """
    Edit food information (nutrition data, description, etc.).
    """
    food = get_object_or_404(Food, slug=slug)
    
    if request.method == 'POST':
        form = FoodForm(request.POST, instance=food)
        if form.is_valid():
            form.save()
            messages.success(request, f"'{food.name}' updated successfully!")
            return redirect('food_detail', slug=food.slug)
    else:
        form = FoodForm(instance=food)
    
    context = {
        'form': form,
        'food': food,
    }
    
    return render(request, 'foods/edit_food.html', context)


def delete_food(request, slug):
    """
    Delete a food and its dataset folder.
    """
    food = get_object_or_404(Food, slug=slug)
    
    if request.method == 'POST':
        food_name = food.name
        
        # Delete dataset folder
        delete_food_dataset(food.slug)
        
        # Delete food from database (cascades to FoodImage)
        food.delete()
        
        messages.success(request, f"'{food_name}' and its dataset deleted successfully!")
        return redirect('index')
    
    context = {
        'food': food,
    }
    
    return render(request, 'foods/delete_food.html', context)


def list_foods(request):
    """
    List all foods in the database.
    """
    foods = Food.objects.all().order_by('name')
    
    context = {
        'foods': foods,
    }
    
    return render(request, 'foods/list_foods.html', context)


@require_http_methods(["GET"])
def api_check_food(request):
    """
    API endpoint to check if a food exists (for AJAX).
    Returns JSON response.
    """
    food_name = request.GET.get('q', '').strip()
    
    if not food_name:
        return JsonResponse({'exists': False, 'food': None})
    
    normalized_name = normalize_food_name(food_name)
    
    food = Food.objects.filter(
        Q(name__iexact=food_name) | Q(slug=normalized_name.replace(' ', '-'))
    ).first()
    
    if food:
        return JsonResponse({
            'exists': True,
            'food': {
                'id': food.id,
                'name': food.name,
                'slug': food.slug,
                'image_count': food.get_images_count(),
            }
        })
    else:
        return JsonResponse({'exists': False, 'food': None})


def upload_image_for_recognition(request):
    """
    Upload an image for food recognition.
    CORE LOGIC:
    1. User uploads an image
    2. ML model predicts food name
    3. If confidence >= 75%:
       - Display recognized food name
       - Show food details
    4. If confidence < 75%:
       - Ask user to confirm/correct food name
       - Suggest ingredient list using AI
       - Add as new food entry to dataset
    """
    if request.method == 'POST':
        uploaded_file = request.FILES.get('image')
        
        if not uploaded_file:
            messages.error(request, "Please upload an image")
            return redirect('upload_image_for_recognition')
        
        try:
            # Save uploaded image temporarily
            import tempfile
            from django.core.files.storage import default_storage
            from .ml_model import get_food_model
            
            temp_path = default_storage.save(
                f'temp/{uploaded_file.name}',
                uploaded_file
            )
            temp_file_path = default_storage.path(temp_path)
            
            # Run prediction
            model = get_food_model()
            prediction = model.predict(temp_file_path)
            
            # Clean up temp file
            if os.path.exists(temp_file_path):
                os.remove(temp_file_path)
            default_storage.delete(temp_path)
            
            logger.info(f"Prediction result: {prediction}")
            
            # Check confidence threshold
            if prediction['recognized'] and prediction['food_name']:
                # High confidence - food recognized
                food = Food.objects.filter(
                    slug=normalize_food_name(prediction['food_name']).replace(' ', '-')
                ).first()
                
                if food:
                    messages.success(
                        request,
                        f"Food recognized! Confidence: {prediction['confidence']*100:.1f}%"
                    )
                    return redirect('food_detail', slug=food.slug)
                else:
                    # Model predicted but food not in DB
                    return redirect(
                        'confirm_recognized_food',
                        food_name=prediction['food_name']
                    )
            else:
                # Low confidence - ask user for confirmation
                context = {
                    'predictions': prediction['all_predictions'],
                    'top_suggestion': prediction['all_predictions'][0][0] if prediction['all_predictions'] else None,
                    'confidence': prediction['confidence'],
                }
                return render(request, 'foods/confirm_food_recognition.html', context)
        
        except Exception as e:
            logger.error(f"Image recognition error: {e}")
            messages.error(request, f"Error processing image: {str(e)}")
            return redirect('upload_image_for_recognition')
    
    return render(request, 'foods/upload_image.html')


def confirm_recognized_food(request, food_name):
    """
    User confirms the AI-recognized food name and can edit ingredients.
    """
    if request.method == 'POST':
        confirmed_name = request.POST.get('food_name', food_name).strip()
        
        # Check if food already exists
        existing_food = Food.objects.filter(
            slug=normalize_food_name(confirmed_name).replace(' ', '-')
        ).first()
        
        if existing_food:
            messages.info(request, f"'{confirmed_name}' already exists in database")
            return redirect('food_detail', slug=existing_food.slug)
        
        # Create new food entry
        food = Food(name=confirmed_name)
        food.save()
        
        logger.info(f"Created new food: {confirmed_name}")
        
        # Redirect to ingredient editor
        return redirect('edit_food_ingredients', slug=food.slug)
    
    context = {
        'food_name': food_name,
        'suggested_name': food_name,
    }
    
    return render(request, 'foods/confirm_food_recognition.html', context)


def edit_food_ingredients(request, slug):
    """
    Edit food ingredients with AI assistance.
    AI can auto-complete missing ingredients from partial data.
    """
    food = get_object_or_404(Food, slug=slug)
    
    if request.method == 'POST':
        # Get ingredients JSON from form
        ingredients_json = request.POST.get('ingredients_json')
        
        try:
            ingredients_data = json.loads(ingredients_json)
            
            # Validate ingredients structure
            from .ai_service import validate_ingredients_json
            is_valid, error_msg = validate_ingredients_json(ingredients_data)
            
            if not is_valid:
                messages.error(request, f"Invalid ingredients data: {error_msg}")
            else:
                food.ingredients = ingredients_data
                
                # Update nutrition fields
                nutrition = ingredients_data.get('nutrition_per_100g', {})
                food.calories = nutrition.get('calories', food.calories)
                food.protein = nutrition.get('protein', food.protein)
                food.fat = nutrition.get('fat', food.fat)
                food.carbohydrates = nutrition.get('carbohydrates', food.carbohydrates)
                food.category = ingredients_data.get('category', food.category)
                
                food.save()
                
                messages.success(request, f"Ingredients for '{food.name}' saved successfully!")
                
                # Download images
                return redirect('download_images', slug=food.slug)
        
        except json.JSONDecodeError:
            messages.error(request, "Invalid JSON format")
    
    # Get current ingredients or generate template
    if food.ingredients:
        ingredients_data = food.ingredients
    else:
        # Generate template or use AI
        partial_ingredients = request.GET.getlist('ingredients')
        description = request.GET.get('description', '')
        
        ingredients_data = complete_ingredients(
            food.name,
            partial_ingredients if partial_ingredients else None,
            description if description else None
        )
    
    context = {
        'food': food,
        'ingredients_data': ingredients_data,
        'ingredients_json': json.dumps(ingredients_data),
    }
    
    return render(request, 'foods/edit_food_ingredients.html', context)


def ai_complete_ingredients(request):
    """
    AJAX endpoint to auto-complete ingredients using AI.
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=400)
    
    food_name = request.POST.get('food_name', '').strip()
    partial_ingredients = request.POST.getlist('partial_ingredients')
    description = request.POST.get('description', '').strip()
    
    if not food_name:
        return JsonResponse({'error': 'Food name required'}, status=400)
    
    try:
        ingredients_data = complete_ingredients(
            food_name,
            partial_ingredients if partial_ingredients else None,
            description if description else None
        )
        
        return JsonResponse({
            'success': True,
            'ingredients': ingredients_data,
        })
    
    except Exception as e:
        logger.error(f"Error completing ingredients: {e}")
        return JsonResponse({'error': str(e)}, status=500)


def download_images_for_food(request, slug):
    """
    Download images for a food from web sources.
    Updates dataset automatically.
    """
    food = get_object_or_404(Food, slug=slug)
    
    if request.method == 'POST':
        try:
            # Create dataset folder
            dataset_path = create_dataset_folder(food.slug)
            
            # Download images
            search_service = get_image_search_service()
            result = search_service.download_food_images(food.name, dataset_path)
            
            if result['success']:
                # Update image count
                food.image_count = result['downloaded']
                food.save()
                
                logger.info(f"Downloaded {result['downloaded']} images for {food.name}")
                messages.success(request, result['message'])
                
                # Retrain model if we have enough data
                request.session['should_retrain_model'] = True
            else:
                messages.warning(request, "No images could be downloaded")
            
            return redirect('food_detail', slug=food.slug)
        
        except Exception as e:
            logger.error(f"Error downloading images: {e}")
            messages.error(request, f"Error downloading images: {str(e)}")
            return redirect('food_detail', slug=food.slug)
    
    context = {
        'food': food,
    }
    
    return render(request, 'foods/download_images_ai.html', context)


def retrain_model(request):
    """
    Retrain the ML model with current dataset.
    Can be triggered manually or automatically when dataset changes.
    """
    try:
        logger.info("Starting model retraining...")
        
        from django.conf import settings
        from .ml_model import get_food_model
        
        dataset_root = settings.DATASET_ROOT
        
        model = get_food_model()
        history = model.train(
            dataset_root=dataset_root,
            epochs=getattr(settings, 'EPOCHS', 10),
            batch_size=getattr(settings, 'BATCH_SIZE', 16),
            validation_split=getattr(settings, 'VALIDATION_SPLIT', 0.2),
        )
        
        if history:
            messages.success(request, "Model retraining completed successfully!")
            logger.info("Model retraining completed")
        else:
            messages.warning(request, "Model retraining failed or no data available")
        
        return redirect('list_foods')
    
    except Exception as e:
        logger.error(f"Model retraining error: {e}")
        messages.error(request, f"Error retraining model: {str(e)}")
        return redirect('list_foods')


@require_http_methods(["GET"])
def model_status(request):
    """
    Get current model status and dataset statistics.
    """
    try:
        from django.conf import settings
        from .ml_model import get_food_model
        
        model = get_food_model()
        dataset_root = settings.DATASET_ROOT
        
        stats = model.get_dataset_stats(dataset_root)
        
        return JsonResponse({
            'success': True,
            'model_loaded': model.model is not None,
            'classes': list(model.class_labels.values()),
            'dataset_stats': stats,
        })
    
    except Exception as e:
        logger.error(f"Error getting model status: {e}")
        return JsonResponse({'success': False, 'error': str(e)}, status=500)
