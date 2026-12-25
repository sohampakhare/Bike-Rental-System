
from django.contrib import admin
from .models import UserProfile, Bike


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):

    list_display = ('user', 'role', 'phone', 'created_at')
    list_filter = ('role',)
    search_fields = ('user__username', 'phone')


@admin.register(Bike)
class BikeAdmin(admin.ModelAdmin):

    list_display = (
        'bike_name',
        'brand',
        'owner',
        'category',
        'rent_per_day',
        'approval_status',
        'is_active'
    )

    list_filter = ('category', 'approval_status', 'is_active')

    search_fields = ('bike_name', 'brand', 'location')

    list_editable = ('approval_status', 'is_active')
