from django.contrib import admin
from .models import UserProfile, Bike, Booking, Review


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
        'image_preview',
        'owner',
        'category',
        'rent_per_day',
        'approval_status',
        'is_active',
    )

    list_filter = ('category', 'approval_status', 'is_active')

    search_fields = ('bike_name', 'brand', 'location')

    list_editable = ('approval_status', 'is_active')

    actions = ['approve_bikes', 'reject_bikes']

    def image_preview(self, obj):
       if obj.image:
        from django.utils.html import format_html
        return format_html(
            '<img src="{}" width="70" height="50" style="object-fit:cover;border-radius:6px;" />',
            obj.image.url
        )
        return "No Image"

    image_preview.short_description = "Bike Image"

    @admin.action(description='Approve selected bikes')
    def approve_bikes(self, request, queryset):
        updated = queryset.update(approval_status='APPROVED')
        self.message_user(request, f'{updated} bike(s) approved successfully.')

    @admin.action(description='Reject selected bikes')
    def reject_bikes(self, request, queryset):
        updated = queryset.update(approval_status='REJECTED')
        self.message_user(request, f'{updated} bike(s) rejected successfully.')


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):

    list_display = (
        'id', 'bike', 'customer', 'start_date',
        'end_date', 'total_amount', 'status', 'created_at',
    )

    list_filter = ('status', 'start_date', 'created_at')

    search_fields = (
        'bike__bike_name',
        'customer__user__username',
    )

    list_editable = ('status',)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):

    list_display = ('id', 'booking', 'rating', 'created_at')

    list_filter = ('rating', 'created_at')

    search_fields = (
        'booking__bike__bike_name',
        'booking__customer__user__username',
    )