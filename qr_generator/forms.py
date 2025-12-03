from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import authenticate
from .models import Registration
from .qr_utils import QRGenerator


class QRForm(forms.Form):
    text = forms.CharField(
        label='Текст или ссылка для QR-кода',
        max_length=1000,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Введите текст или ссылку...'
        })
    )


    width = forms.IntegerField(
        label='Ширина (пиксели)',
        min_value=100,
        max_value=2000,
        initial=300,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'min': '100',
            'max': '2000',
            'step': '50'
        })
    )

    height = forms.IntegerField(
        label='Высота (пиксели)',
        min_value=100,
        max_value=2000,
        initial=300,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'min': '100',
            'max': '2000',
            'step': '50'
        })
    )


    preset_size = forms.ChoiceField(
        label='Быстрые настройки',
        required=False,
        choices=[
            ('', 'Выберите пресет'),
            ('square_200', 'Квадрат 200x200'),
            ('square_300', 'Квадрат 300x300'),
            ('square_500', 'Квадрат 500x500'),
            ('rectangle_300x150', 'Прямоугольник 300x150'),
            ('rectangle_400x200', 'Прямоугольник 400x200'),
            ('rectangle_600x300', 'Прямоугольник 600x300'),
            ('wide_800x200', 'Широкий 800x200'),
            ('instagram_1080x1080', 'Instagram 1080x1080'),
        ],
        widget=forms.Select(attrs={
            'class': 'form-select',
            'id': 'preset-selector'
        })
    )

    format_type = forms.ChoiceField(
        label='Формат файла',
        choices=[(key, value) for key, value in QRGenerator.get_supported_formats().items()],
        initial='PNG',
        widget=forms.Select(attrs={'class': 'form-select'})
    )


    aspect_ratio = forms.ChoiceField(
        label='Соотношение сторон',
        choices=[
            ('free', 'Произвольное'),
            ('square', 'Квадрат (1:1)'),
            ('wide', 'Широкий (16:9)'),
            ('portrait', 'Портрет (9:16)'),
        ],
        initial='free',
        widget=forms.Select(attrs={
            'class': 'form-select',
            'id': 'aspect-ratio-selector'
        })
    )

class RegistrationForm(forms.ModelForm):

    class Meta:
        model = Registration
        fields = ['name', 'email', 'phone', 'company', 'interests']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ваше имя'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ваш email'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ваш телефон (необязательно)'
            }),
            'company': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ваша компания (необязательно)'
            }),
            'interests': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Что вас интересует?',
                'rows': 3
            }),
        }
