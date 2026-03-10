from django.contrib import admin
from .models import UserProfile, WasteRequest

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role']
    list_filter = ['role']

@admin.register(WasteRequest)
class WasteRequestAdmin(admin.ModelAdmin):
    list_display = ['area', 'waste_type', 'status', 'citizen', 'created_at']
    list_filter = ['status', 'waste_type', 'area']
    search_fields = ['area', 'street', 'landmark']
