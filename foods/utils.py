"""
Utility functions for food management system.
Includes image downloading, name normalization, and dataset management.
"""

import os
import requests
import time
from pathlib import Path
from PIL import Image
from io import BytesIO
import logging
from django.conf import settings

logger = logging.getLogger(__name__)


def normalize_food_name(food_name):
    """
    Normalize food name for consistency.
    - Convert to lowercase
    - Strip whitespace
    - Replace spaces with hyphens
    
    Args:
        food_name (str): Raw food name from user input
    
    Returns:
        str: Normalized food name
    """
    normalized = food_name.lower().strip().replace(' ', '-')
    return normalized


def create_dataset_folder(food_slug):
    """
    Create dataset folder for a food if it doesn't exist.
    Structure: dataset/food_slug/
    
    Args:
        food_slug (str): The food slug identifier
    
    Returns:
        str: Path to the dataset folder
    """
    folder_path = os.path.join(settings.DATASET_ROOT, food_slug)
    os.makedirs(folder_path, exist_ok=True)
    logger.info(f"Dataset folder created/verified: {folder_path}")
    return folder_path


def is_valid_image_file(file_path):
    """
    Check if a downloaded file is a valid image.
    
    Args:
        file_path (str): Path to the file
    
    Returns:
        bool: True if valid image, False otherwise
    """
    try:
        img = Image.open(file_path)
        img.verify()
        return True
    except Exception as e:
        logger.warning(f"Invalid image file {file_path}: {str(e)}")
        return False


def download_image_from_url(url, save_path, timeout=10):
    """
    Download a single image from URL with validation.
    
    Args:
        url (str): Image URL
        save_path (str): Path where image should be saved
        timeout (int): Download timeout in seconds
    
    Returns:
        tuple: (success: bool, file_size: int or None, error_msg: str or None)
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, timeout=timeout, headers=headers, stream=True)
        response.raise_for_status()
        
        # Check content size before downloading
        content_length = int(response.headers.get('content-length', 0))
        if content_length > settings.MAX_IMAGE_SIZE:
            return False, None, f"File too large: {content_length} bytes"
        
        # Download and validate
        with open(save_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        
        # Validate it's a real image
        if not is_valid_image_file(save_path):
            os.remove(save_path)
            return False, None, "Invalid image file"
        
        file_size = os.path.getsize(save_path)
        logger.info(f"Successfully downloaded image to {save_path} ({file_size} bytes)")
        return True, file_size, None
        
    except requests.Timeout:
        return False, None, "Download timeout"
    except requests.RequestException as e:
        return False, None, f"Network error: {str(e)}"
    except Exception as e:
        if os.path.exists(save_path):
            os.remove(save_path)
        return False, None, f"Error: {str(e)}"


def download_food_images_bing(food_name, food_slug, max_images=None):
    """
    Download food images from Bing Images using bing-image-downloader.
    
    Args:
        food_name (str): Name of the food
        food_slug (str): Slug identifier for the food
        max_images (int): Maximum number of images to download
    
    Returns:
        dict: {
            'success': bool,
            'downloaded_count': int,
            'failed_count': int,
            'image_files': list of saved filenames,
            'errors': list of error messages
        }
    """
    if max_images is None:
        max_images = settings.IMAGES_PER_FOOD
    
    result = {
        'success': False,
        'downloaded_count': 0,
        'failed_count': 0,
        'image_files': [],
        'errors': []
    }
    
    try:
        from bing_image_downloader import downloader
        
        dataset_folder = create_dataset_folder(food_slug)
        
        logger.info(f"Starting to download {max_images} images for {food_name}")
        
        # Create temporary folder for download
        temp_folder = os.path.join(dataset_folder, 'temp_download')
        os.makedirs(temp_folder, exist_ok=True)
        
        downloader.download(
            query=food_name,
            limit=max_images,
            output_dir="dataset",
            adult_filter_off=True,
            force_replace=False,
            timeout=settings.IMAGE_DOWNLOAD_TIMEOUT,
            verbose=False
        )
        
        # Move downloaded images to final location with proper naming
        source_folder = os.path.join("dataset", food_slug)
        counter = 1
        
        if os.path.exists(source_folder):
            for filename in os.listdir(source_folder):
                if filename.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp')):
                    src_path = os.path.join(source_folder, filename)
                    
                    # Rename with consistent numbering
                    new_filename = f"image_{counter:03d}.jpg"
                    dst_path = os.path.join(dataset_folder, new_filename)
                    
                    try:
                        # Convert to JPG if needed
                        img = Image.open(src_path)
                        if img.mode in ('RGBA', 'LA', 'P'):
                            img = img.convert('RGB')
                        img.save(dst_path, 'JPEG', quality=85)
                        
                        result['downloaded_count'] += 1
                        result['image_files'].append(new_filename)
                        counter += 1
                        logger.info(f"Saved image: {new_filename}")
                        
                    except Exception as e:
                        result['failed_count'] += 1
                        result['errors'].append(f"Failed to process {filename}: {str(e)}")
                        logger.error(f"Error processing image {filename}: {str(e)}")
                    
                    # Clean up source
                    try:
                        os.remove(src_path)
                    except:
                        pass
        
        result['success'] = result['downloaded_count'] > 0
        logger.info(f"Download complete: {result['downloaded_count']} successful, {result['failed_count']} failed")
        
    except ImportError:
        result['errors'].append("bing-image-downloader not installed")
        logger.error("bing-image-downloader not installed")
    except Exception as e:
        result['errors'].append(f"Download error: {str(e)}")
        logger.error(f"Error downloading images: {str(e)}")
    
    return result


def get_food_images_from_dataset(food_slug):
    """
    Get list of image files from dataset folder.
    
    Args:
        food_slug (str): Food slug identifier
    
    Returns:
        list: List of image filenames in the folder
    """
    folder_path = os.path.join(settings.DATASET_ROOT, food_slug)
    
    if not os.path.exists(folder_path):
        return []
    
    images = []
    for filename in os.listdir(folder_path):
        if filename.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp')):
            images.append(filename)
    
    return sorted(images)


def delete_food_dataset(food_slug):
    """
    Delete dataset folder for a food.
    
    Args:
        food_slug (str): Food slug identifier
    
    Returns:
        bool: True if successful, False otherwise
    """
    import shutil
    
    folder_path = os.path.join(settings.DATASET_ROOT, food_slug)
    
    try:
        if os.path.exists(folder_path):
            shutil.rmtree(folder_path)
            logger.info(f"Deleted dataset folder: {folder_path}")
            return True
        return False
    except Exception as e:
        logger.error(f"Error deleting dataset folder {folder_path}: {str(e)}")
        return False


def get_dataset_size(food_slug):
    """
    Get total size of dataset folder in MB.
    
    Args:
        food_slug (str): Food slug identifier
    
    Returns:
        float: Size in MB
    """
    folder_path = os.path.join(settings.DATASET_ROOT, food_slug)
    
    if not os.path.exists(folder_path):
        return 0.0
    
    total_size = 0
    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)
        if os.path.isfile(file_path):
            total_size += os.path.getsize(file_path)
    
    return round(total_size / (1024 * 1024), 2)  # Convert to MB
