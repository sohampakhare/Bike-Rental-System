
from django.contrib import admin
from .models import UserProfile, Bike
from .models import UserProfile, Bike, Booking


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


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'bike',
        'customer',
        'start_date',
        'end_date',
        'total_amount',
        'status',
        'created_at',
    )

    list_filter = (
        'status',
        'start_date',
        'created_at',
    )

    search_fields = (
        'bike__bike_name',
        'customer__user__username',
    )

    list_editable = ('status',)
