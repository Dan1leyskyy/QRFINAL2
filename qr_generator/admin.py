from django.contrib import admin
from .models import Registration


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'company', 'phone', 'registration_date')
    list_filter = ('registration_date', 'company')
    search_fields = ('name', 'email', 'company', 'phone', 'interests')
    ordering = ('-registration_date',)
    readonly_fields = ('registration_date',)

    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'email', 'phone', 'company')
        }),
        ('Дополнительная информация', {
            'fields': ('interests', 'registration_date'),
            'classes': ('collapse',)
        }),
    )