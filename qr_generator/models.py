from django.db import models
from django.utils import timezone


class Registration(models.Model):
    name = models.CharField(max_length=100, verbose_name='Имя')
    email = models.EmailField(verbose_name='Email')
    phone = models.CharField(max_length=20, blank=True, verbose_name='Телефон')
    company = models.CharField(max_length=100, blank=True, verbose_name='Компания')
    registration_date = models.DateTimeField(default=timezone.now, verbose_name='Дата регистрации')
    interests = models.TextField(blank=True, verbose_name='Интересы')

    class Meta:
        verbose_name = 'Регистрация'
        verbose_name_plural = 'Регистрации'
        ordering = ['-registration_date']

    def __str__(self):
        return f"{self.name} ({self.email})"
