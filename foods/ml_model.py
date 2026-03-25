"""
TensorFlow/Keras model for food image recognition.
Uses MobileNetV2 transfer learning for efficient training and prediction.
Optional: TensorFlow is only imported when needed.
"""

import os
import json
import logging
import numpy as np
from pathlib import Path
from django.conf import settings
from PIL import Image

logger = logging.getLogger(__name__)

# TensorFlow imports are lazy-loaded when needed to allow app startup without tensorflow
try:
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras import layers
    from tensorflow.keras.preprocessing.image import ImageDataGenerator, load_img, img_to_array
    TF_AVAILABLE = True
except ImportError:
    TF_AVAILABLE = False
    logger.warning("TensorFlow not available. Local YOLOv8 recognition disabled. Using OpenAI Vision API fallback.")


class FoodImageModel:
    """
    Food Image Recognition Model using transfer learning.
    """
    
    def __init__(self, model_path=None):
        """
        Initialize the model.
        
        Args:
            model_path (str, optional): Path to saved model. If None, uses default.
        """
        self.model_path = model_path or getattr(
            settings, 'FOOD_MODEL_PATH', 
            os.path.join(settings.BASE_DIR, 'models', 'food_model.h5')
        )
        self.classes_path = os.path.join(
            os.path.dirname(self.model_path), 'classes.json'
        )
        self.model = None
        self.class_labels = {}
        self.image_size = (224, 224)
        
        self._ensure_model_dir()
    
    def _ensure_model_dir(self):
        """Ensure model directory exists."""
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
    
    def load_model(self):
        """Load model from disk."""
        if os.path.exists(self.model_path):
            try:
                self.model = keras.models.load_model(self.model_path)
                logger.info(f"Model loaded from {self.model_path}")
            except Exception as e:
                logger.error(f"Failed to load model: {e}")
                self.model = None
        else:
            logger.warning(f"Model not found at {self.model_path}")
        
        # Load class labels
        if os.path.exists(self.classes_path):
            try:
                with open(self.classes_path, 'r') as f:
                    self.class_labels = json.load(f)
            except Exception as e:
                logger.error(f"Failed to load class labels: {e}")
    
    def build_model(self, num_classes):
        """
        Build transfer learning model using MobileNetV2.
        
        Args:
            num_classes (int): Number of food classes
        
        Returns:
            keras.Model: Compiled model
        """
        # Load pre-trained MobileNetV2
        base_model = keras.applications.MobileNetV2(
            input_shape=(224, 224, 3),
            include_top=False,
            weights='imagenet'
        )
        
        # Freeze base model weights
        base_model.trainable = False
        
        # Build custom top layers
        model = keras.Sequential([
            base_model,
            layers.GlobalAveragePooling2D(),
            layers.Dense(256, activation='relu'),
            layers.Dropout(0.5),
            layers.Dense(128, activation='relu'),
            layers.Dropout(0.3),
            layers.Dense(num_classes, activation='softmax')
        ])
        
        # Compile
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        self.model = model
        return model
    
    def train(self, dataset_root, epochs=10, batch_size=16, validation_split=0.2):
        """
        Train the model on food dataset.
        
        Args:
            dataset_root (str): Path to dataset folder (structure: dataset/food_name/images/)
            epochs (int): Number of training epochs
            batch_size (int): Batch size for training
            validation_split (float): Validation data percentage
        
        Returns:
            dict: Training history
        """
        logger.info("Starting model training...")
        
        # Get food classes from dataset folders
        food_classes = self._get_food_classes(dataset_root)
        
        if len(food_classes) == 0:
            logger.error("No food classes found in dataset")
            return None
        
        logger.info(f"Found {len(food_classes)} food classes: {food_classes}")
        
        # Build or load model
        if self.model is None:
            self.build_model(len(food_classes))
        
        # Save class labels
        self.class_labels = {i: food for i, food in enumerate(food_classes)}
        self._save_class_labels()
        
        # Prepare data generators
        train_datagen = ImageDataGenerator(
            rescale=1./255,
            rotation_range=20,
            width_shift_range=0.2,
            height_shift_range=0.2,
            horizontal_flip=True,
            zoom_range=0.2,
            validation_split=validation_split
        )
        
        # Load and augment training data
        train_generator = train_datagen.flow_from_directory(
            dataset_root,
            target_size=self.image_size,
            batch_size=batch_size,
            class_mode='categorical',
            subset='training',
            classes=food_classes
        )
        
        validation_generator = train_datagen.flow_from_directory(
            dataset_root,
            target_size=self.image_size,
            batch_size=batch_size,
            class_mode='categorical',
            subset='validation',
            classes=food_classes
        )
        
        # Train
        history = self.model.fit(
            train_generator,
            epochs=epochs,
            validation_data=validation_generator,
            callbacks=[
                keras.callbacks.EarlyStopping(
                    monitor='val_loss',
                    patience=3,
                    restore_best_weights=True
                ),
                keras.callbacks.ReduceLROnPlateau(
                    monitor='val_loss',
                    factor=0.5,
                    patience=2,
                    min_lr=1e-7
                )
            ]
        )
        
        # Save model
        self.save_model()
        
        logger.info("Training completed successfully")
        return history.history
    
    def predict(self, image_path, confidence_threshold=0.75):
        """
        Predict food from image.
        
        Args:
            image_path (str): Path to image file
            confidence_threshold (float): Minimum confidence (0.75 = 75%)
        
        Returns:
            dict: {
                'food_name': str or None,
                'confidence': float,
                'all_predictions': list of (food, confidence) tuples,
                'recognized': bool (confidence >= threshold)
            }
        """
        if self.model is None:
            logger.error("Model not loaded. Call load_model() first.")
            return {
                'food_name': None,
                'confidence': 0.0,
                'all_predictions': [],
                'recognized': False
            }
        
        try:
            # Load and preprocess image
            image = load_img(image_path, target_size=self.image_size)
            image_array = img_to_array(image)
            image_array = np.expand_dims(image_array, axis=0)
            image_array = image_array / 255.0
            
            # Predict
            predictions = self.model.predict(image_array, verbose=0)
            pred_probs = predictions[0]
            
            # Get top predictions
            top_indices = np.argsort(pred_probs)[::-1]
            
            top_predictions = []
            for idx in top_indices[:5]:
                food_name = self.class_labels.get(idx, f"Unknown_{idx}")
                confidence = float(pred_probs[idx])
                top_predictions.append((food_name, confidence))
            
            # Get best prediction
            best_idx = top_indices[0]
            best_food = self.class_labels.get(best_idx, None)
            best_confidence = float(pred_probs[best_idx])
            
            recognized = best_confidence >= confidence_threshold
            
            return {
                'food_name': best_food if recognized else None,
                'confidence': best_confidence,
                'all_predictions': top_predictions,
                'recognized': recognized
            }
            
        except Exception as e:
            logger.error(f"Prediction error: {e}")
            return {
                'food_name': None,
                'confidence': 0.0,
                'all_predictions': [],
                'recognized': False,
                'error': str(e)
            }
    
    def save_model(self):
        """Save model to disk."""
        try:
            if self.model is not None:
                self.model.save(self.model_path)
                logger.info(f"Model saved to {self.model_path}")
        except Exception as e:
            logger.error(f"Failed to save model: {e}")
    
    def _save_class_labels(self):
        """Save class labels mapping."""
        try:
            with open(self.classes_path, 'w') as f:
                json.dump(self.class_labels, f, indent=2)
            logger.info(f"Class labels saved to {self.classes_path}")
        except Exception as e:
            logger.error(f"Failed to save class labels: {e}")
    
    @staticmethod
    def _get_food_classes(dataset_root):
        """
        Get list of food classes from dataset directory structure.
        Assumes structure: dataset_root/food_name/images/
        
        Returns:
            list: Food class names
        """
        classes = []
        
        if not os.path.exists(dataset_root):
            return classes
        
        for item in os.listdir(dataset_root):
            item_path = os.path.join(dataset_root, item)
            
            # Check if it's a directory with images
            if os.path.isdir(item_path):
                images_dir = os.path.join(item_path)
                image_files = [f for f in os.listdir(images_dir) 
                              if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif'))]
                
                if image_files:
                    classes.append(item)
        
        return sorted(classes)
    
    def get_dataset_stats(self, dataset_root):
        """
        Get statistics about the dataset.
        
        Returns:
            dict: Dataset statistics
        """
        stats = {
            'total_classes': 0,
            'total_images': 0,
            'classes_info': {}
        }
        
        if not os.path.exists(dataset_root):
            return stats
        
        for food_dir in os.listdir(dataset_root):
            food_path = os.path.join(dataset_root, food_dir)
            if os.path.isdir(food_path):
                image_files = [f for f in os.listdir(food_path)
                              if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif'))]
                
                if image_files:
                    stats['total_classes'] += 1
                    stats['total_images'] += len(image_files)
                    stats['classes_info'][food_dir] = len(image_files)
        
        return stats


# Global model instance
_model_instance = None


def get_food_model():
    """Get or create global model instance."""
    global _model_instance
    if _model_instance is None:
        _model_instance = FoodImageModel()
        _model_instance.load_model()
    return _model_instance
