"""
Image Search Service for fetching food images from the web.
Uses Bing Image Search API or fallback methods.
"""

import os
import logging
import requests
from pathlib import Path
from PIL import Image
from io import BytesIO
from django.conf import settings

logger = logging.getLogger(__name__)


class ImageSearchService:
    """Service for downloading food images from web sources."""
    
    def __init__(self):
        """Initialize image search service."""
        self.bing_api_key = getattr(settings, 'BING_SEARCH_API_KEY', None)
        self.max_images = getattr(settings, 'MAX_IMAGES_PER_FOOD', 10)
    
    def download_food_images(self, food_name, dataset_path, num_images=None):
        """
        Download images for a food from multiple sources.
        
        Args:
            food_name (str): Name of the food
            dataset_path (str): Path to save images
            num_images (int, optional): Number of images to download
        
        Returns:
            dict: {
                'success': bool,
                'downloaded': int,
                'failed': int,
                'images': [list of saved image paths],
                'message': str
            }
        """
        num_images = num_images or self.max_images
        os.makedirs(dataset_path, exist_ok=True)
        
        images_downloaded = []
        errors = []
        
        # Try different sources
        logger.info(f"Searching for images of '{food_name}'...")
        
        # Method 1: Bing Image Search API
        if self.bing_api_key:
            bing_images = self._download_from_bing(food_name, num_images)
            images_downloaded.extend(bing_images)
        
        # Method 2: Unsplash/Pexels fallback
        if len(images_downloaded) < num_images:
            unsplash_images = self._download_from_unsplash(
                food_name, 
                num_images - len(images_downloaded)
            )
            images_downloaded.extend(unsplash_images)
        
        # Save downloaded images
        saved_images = []
        for idx, image_data in enumerate(images_downloaded[:num_images]):
            try:
                filename = f"{food_name.lower().replace(' ', '_')}_{idx+1}.jpg"
                filepath = os.path.join(dataset_path, filename)
                
                # Save image
                image = Image.open(BytesIO(image_data))
                image = image.convert('RGB')
                image.save(filepath, 'JPEG', quality=85)
                
                saved_images.append(filepath)
                logger.info(f"Saved image: {filepath}")
            except Exception as e:
                logger.error(f"Failed to save image {idx}: {e}")
                errors.append(str(e))
        
        return {
            'success': len(saved_images) > 0,
            'downloaded': len(saved_images),
            'failed': len(images_downloaded) - len(saved_images),
            'images': saved_images,
            'message': f"Downloaded {len(saved_images)} images for {food_name}"
        }
    
    def _download_from_bing(self, food_name, num_images):
        """
        Download images using Bing Image Search API.
        
        Args:
            food_name (str): Food name to search
            num_images (int): Number of images to download
        
        Returns:
            list: List of image data (bytes)
        """
        if not self.bing_api_key:
            return []
        
        try:
            images = []
            url = "https://api.bing.microsoft.com/v7.0/images/search"
            
            headers = {"Ocp-Apim-Subscription-Key": self.bing_api_key}
            params = {
                "q": f"{food_name} food",
                "count": num_images,
                "imageType": "Photo",
                "aspect": "square",
                "size": "medium",
                "license": "public"
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            response.raise_for_status()
            
            search_results = response.json()
            
            if 'value' not in search_results:
                logger.warning("No images found in Bing response")
                return []
            
            # Download images
            for result in search_results['value'][:num_images]:
                try:
                    image_url = result.get('contentUrl')
                    if not image_url:
                        continue
                    
                    img_response = requests.get(image_url, timeout=10)
                    img_response.raise_for_status()
                    images.append(img_response.content)
                    logger.info(f"Downloaded image from Bing: {image_url[:50]}...")
                    
                except Exception as e:
                    logger.warning(f"Failed to download image from Bing: {e}")
                    continue
            
            return images
        
        except Exception as e:
            logger.error(f"Bing Image Search API error: {e}")
            return []
    
    def _download_from_unsplash(self, food_name, num_images):
        """
        Download images from Unsplash API (free, no key required).
        
        Args:
            food_name (str): Food name to search
            num_images (int): Number of images to download
        
        Returns:
            list: List of image data (bytes)
        """
        try:
            images = []
            url = "https://api.unsplash.com/search/photos"
            
            # Free public access to Unsplash (no API key needed for basic usage)
            params = {
                "query": food_name,
                "per_page": num_images,
                "order_by": "relevant"
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            results = response.json()
            
            if 'results' not in results or not results['results']:
                logger.info("No results from Unsplash")
                return []
            
            # Download images
            for result in results['results'][:num_images]:
                try:
                    image_url = result['urls']['regular']
                    
                    img_response = requests.get(image_url, timeout=10)
                    img_response.raise_for_status()
                    images.append(img_response.content)
                    logger.info(f"Downloaded image from Unsplash: {image_url[:50]}...")
                    
                except Exception as e:
                    logger.warning(f"Failed to download image from Unsplash: {e}")
                    continue
            
            return images
        
        except Exception as e:
            logger.error(f"Unsplash API error: {e}")
            return []
    
    def _download_from_pexels(self, food_name, num_images):
        """
        Download images from Pexels API (free, no key needed).
        
        Args:
            food_name (str): Food name to search
            num_images (int): Number of images to download
        
        Returns:
            list: List of image data (bytes)
        """
        try:
            images = []
            url = "https://api.pexels.com/v1/search"
            
            headers = {
                "Authorization": getattr(settings, 'PEXELS_API_KEY', 'DEMO_KEY_PEXELS')
            }
            
            params = {
                "query": food_name,
                "per_page": num_images,
                "page": 1
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            response.raise_for_status()
            
            results = response.json()
            
            if 'photos' not in results or not results['photos']:
                logger.info("No results from Pexels")
                return []
            
            # Download images
            for photo in results['photos'][:num_images]:
                try:
                    image_url = photo['src']['medium']
                    
                    img_response = requests.get(image_url, timeout=10)
                    img_response.raise_for_status()
                    images.append(img_response.content)
                    logger.info(f"Downloaded image from Pexels: {image_url[:50]}...")
                    
                except Exception as e:
                    logger.warning(f"Failed to download image from Pexels: {e}")
                    continue
            
            return images
        
        except Exception as e:
            logger.error(f"Pexels API error: {e}")
            return []


# Global service instance
_search_service = None


def get_image_search_service():
    """Get or create global image search service instance."""
    global _search_service
    if _search_service is None:
        _search_service = ImageSearchService()
    return _search_service
