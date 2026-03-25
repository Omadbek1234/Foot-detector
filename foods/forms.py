from django import forms
from .models import Food
import json


class FoodSearchForm(forms.Form):
    """Form for searching food by name."""
    
    food_name = forms.CharField(
        max_length=255,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control search-input',
            'placeholder': 'Enter food name (e.g., apple, chicken, rice)',
            'autocomplete': 'off',
        })
    )


class FoodForm(forms.ModelForm):
    """Form for creating/editing food information."""
    
    class Meta:
        model = Food
        fields = ['name', 'description', 'category', 'calories', 'protein', 'fat', 'carbohydrates']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Food name',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Description',
                'rows': 4,
            }),
            'category': forms.Select(attrs={
                'class': 'form-control',
            }),
            'calories': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Calories (kcal)',
            }),
            'protein': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Protein (g)',
                'step': '0.1',
            }),
            'fat': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Fat (g)',
                'step': '0.1',
            }),
            'carbohydrates': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Carbohydrates (g)',
                'step': '0.1',
            }),
        }


class QuickAddFoodForm(forms.Form):
    """Quick form to add a food with just the name (can edit details later)."""
    
    food_name = forms.CharField(
        max_length=255,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter food name',
            'value': '',
        })
    )
    download_images = forms.BooleanField(
        required=False,
        initial=True,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input',
        }),
        label='Download images automatically'
    )


class ImageUploadForm(forms.Form):
    """Form for uploading an image for food recognition."""
    
    image = forms.ImageField(
        required=True,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*',
        }),
        label='Upload Food Image'
    )


class FoodIngredientsForm(forms.Form):
    """Form for editing food ingredients."""
    
    ingredients_json = forms.CharField(
        required=True,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 10,
            'placeholder': 'Paste or edit ingredients JSON here',
        }),
        label='Ingredients (JSON Format)'
    )
    
    def clean_ingredients_json(self):
        """Validate JSON format."""
        data = self.cleaned_data['ingredients_json']
        try:
            json.loads(data)
        except json.JSONDecodeError as e:
            raise forms.ValidationError(f"Invalid JSON: {str(e)}")
        return data
