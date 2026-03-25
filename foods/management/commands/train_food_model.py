"""
Django management command to train/retrain the food recognition model.
Usage: python manage.py train_food_model [--epochs 10] [--batch-size 16]
"""

from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
import logging
from foods.ml_model import FoodImageModel

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Train or retrain the food recognition model'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--epochs',
            type=int,
            default=10,
            help='Number of training epochs (default: 10)'
        )
        parser.add_argument(
            '--batch-size',
            type=int,
            default=16,
            help='Batch size for training (default: 16)'
        )
        parser.add_argument(
            '--validation-split',
            type=float,
            default=0.2,
            help='Validation data split ratio (default: 0.2)'
        )
        parser.add_argument(
            '--epochs',
            type=int,
            default=10,
            help='Number of training epochs (default: 10)'
        )
    
    def handle(self, *args, **options):
        epochs = options['epochs']
        batch_size = options['batch_size']
        validation_split = options['validation_split']
        
        self.stdout.write(
            self.style.SUCCESS('Starting Food Model Training...')
        )
        self.stdout.write(f'Epochs: {epochs}')
        self.stdout.write(f'Batch Size: {batch_size}')
        self.stdout.write(f'Validation Split: {validation_split}')
        
        try:
            dataset_root = settings.DATASET_ROOT
            self.stdout.write(f'Dataset Root: {dataset_root}')
            
            # Initialize model
            model = FoodImageModel()
            
            # Get dataset stats
            stats = model.get_dataset_stats(dataset_root)
            self.stdout.write(
                self.style.WARNING(
                    f'Dataset Stats: {stats["total_classes"]} classes, '
                    f'{stats["total_images"]} total images'
                )
            )
            
            if stats['total_classes'] == 0:
                raise CommandError(
                    'No food classes found in dataset. '
                    'Please add food images first.'
                )
            
            if stats['total_images'] < 10:
                raise CommandError(
                    'Insufficient data for training. '
                    f'Found {stats["total_images"]} images, need at least 10.'
                )
            
            # Train model
            history = model.train(
                dataset_root=dataset_root,
                epochs=epochs,
                batch_size=batch_size,
                validation_split=validation_split,
            )
            
            if history:
                self.stdout.write(
                    self.style.SUCCESS('Model training completed successfully!')
                )
                self.stdout.write(f'\nTraining History:')
                self.stdout.write(f'  Final Loss: {history["loss"][-1]:.4f}')
                self.stdout.write(f'  Final Accuracy: {history["accuracy"][-1]:.4f}')
                self.stdout.write(f'  Final Val Loss: {history["val_loss"][-1]:.4f}')
                self.stdout.write(f'  Final Val Accuracy: {history["val_accuracy"][-1]:.4f}')
            else:
                raise CommandError('Model training failed.')
        
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Training Error: {str(e)}')
            )
            logger.exception('Model training failed')
            raise CommandError(f'Training failed: {str(e)}')
