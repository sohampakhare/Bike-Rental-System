
from django.urls import path
from . import views

urlpatterns = [
       
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),


    path('owner-dashboard/', views.owner_dashboard, name='owner_dashboard'),
    path('owner/my-bikes/', views.my_bikes, name='my_bikes'),
    path('customer-dashboard/', views.customer_dashboard, name='customer_dashboard'),

    path('owner/add-bike/', views.add_bike, name='add_bike'),
    

]

