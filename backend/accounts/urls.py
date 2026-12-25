
from django.urls import path
from . import views

urlpatterns = [
       
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),


    path('owner-dashboard/', views.owner_dashboard, name='owner_dashboard'),
    path('owner/my-bikes/', views.my_bikes, name='my_bikes'),
    path('owner/edit-bike/<int:pk>/', views.edit_bike, name='edit_bike'),
    path('owner/delete-bike/<int:pk>/',views.delete_bike, name='delete_bike'),

    path('customer-dashboard/', views.customer_dashboard, name='customer_dashboard'),

    path('owner/add-bike/', views.add_bike, name='add_bike'),


    path('bike/<int:pk>/', views.bike_detail, name='bike_detail'),
    path('bike/<int:pk>/book/', views.create_booking,  name='create_booking'),


    path(
    'owner/booking-requests/',
    views.owner_booking_requests,
    name='owner_booking_requests'
),

path(
    'owner/booking/<int:pk>/accept/',
    views.accept_booking,
    name='accept_booking'
),

path(
    'owner/booking/<int:pk>/reject/',
    views.reject_booking,
    name='reject_booking'
),

path(
    'owner/rental-history/',
    views.owner_rental_history,
    name='owner_rental_history'
),

path('owner/profile/', views.owner_profile, name='owner_profile'),
path('customer/profile/', views.customer_profile, name='customer_profile'),
path('customer/bookings/', views.customer_bookings, name='customer_bookings'),
path('customer/booking/<int:pk>/cancel/', views.cancel_booking,  name='cancel_booking'),

path('customer/booking/<int:pk>/review/',views.submit_review, name='submit_review'),
path('owner/booking/<int:pk>/complete/', views.complete_booking, name='complete_booking'),
path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
]


