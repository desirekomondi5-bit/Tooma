from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser


class CustomAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Informations Tooma', {'fields': ('role', 'photo_profil', 'bio')}),
    )
    list_display = ('username', 'email','role','is_active')
    list_filter = ('role',)  # Add a comma to make it a tuple

# Register your models here.
admin.site.register(CustomUser, CustomAdmin)