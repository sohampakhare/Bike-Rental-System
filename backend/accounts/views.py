
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import render, redirect
from .models import UserProfile, Bike
from django.db.models import Q
from .forms import RegisterForm, BikeForm

from .forms import RegisterForm
from .models import UserProfile


# Redirect user according to their role
def redirect_user(user):

    if user.is_superuser:
        return redirect('/admin/')

    if hasattr(user, 'userprofile'):

        if user.userprofile.role == 'OWNER':
            return redirect('owner_dashboard')

        elif user.userprofile.role == 'CUSTOMER':
            return redirect('customer_dashboard')

    return redirect('home')


# Registration
def register(request):

    if request.user.is_authenticated:
        return redirect_user(request.user)

    if request.method == 'POST':

        form = RegisterForm(request.POST)

        if form.is_valid():

            with transaction.atomic():

                user = User.objects.create_user(
                    username=form.cleaned_data['username'],
                    email=form.cleaned_data['email'],
                    password=form.cleaned_data['password']
                )

                UserProfile.objects.create(
                    user=user,
                    role=form.cleaned_data['role']
                )

            login(request, user)

            return redirect_user(user)

    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {
        'form': form
    })


# Login
def user_login(request):

    if request.user.is_authenticated:
        return redirect_user(request.user)

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect_user(user)

        return render(request, 'accounts/login.html', {
            'error': 'Invalid username or password'
        })

    return render(request, 'accounts/login.html')


# Public Home Page

def home(request):
    bikes = Bike.objects.filter(
        approval_status='APPROVED',
        is_active=True
    ).order_by('-created_at')

    q = request.GET.get('q', '').strip()
    category = request.GET.get('category', '').strip()
    location = request.GET.get('location', '').strip()

    if q:
        bikes = bikes.filter(
            Q(bike_name__icontains=q) |
            Q(brand__icontains=q)
        )

    if category:
        bikes = bikes.filter(category=category)

    if location:
        bikes = bikes.filter(location__icontains=location)

    bikes = bikes[:6]

    return render(request, 'accounts/home.html', {'bikes': bikes})



# Logout
def user_logout(request):

    logout(request)

    return redirect('home')


# Owner Dashboard
@login_required
def owner_dashboard(request):
    if request.user.is_superuser:
        return redirect('/admin/')

    if not hasattr(request.user, 'userprofile'):
        return redirect('home')

    if request.user.userprofile.role != 'OWNER':
        return redirect_user(request.user)

    owner_bikes = Bike.objects.filter(owner=request.user.userprofile)

    context = {
        'total_bikes': owner_bikes.count(),
        'active_bikes': owner_bikes.filter(
            is_active=True,
            approval_status='APPROVED'
        ).count(),
    }

    return render(
        request,
        'accounts/owner_dashboard.html',
        context
    )

#my bikess

@login_required
def my_bikes(request):

    if request.user.is_superuser:
        return redirect('/admin/')

    if not hasattr(request.user, 'userprofile'):
        return redirect('home')

    if request.user.userprofile.role != 'OWNER':
        return redirect_user(request.user)

    bikes = Bike.objects.filter(
        owner=request.user.userprofile
    ).order_by('-created_at')

    context = {
        'bikes': bikes,
        'total_bikes': bikes.count(),
    }

    return render(
        request,
        'accounts/my_bikes.html',
        context
    )



# Customer Dashboard
@login_required
def customer_dashboard(request):

    if request.user.is_superuser:
        return redirect('/admin/')

    if not hasattr(request.user, 'userprofile'):
        return redirect('home')

    if request.user.userprofile.role != 'CUSTOMER':
        return redirect_user(request.user)

    return render(request, 'accounts/customer_dashboard.html')

#add ne bike
@login_required
def add_bike(request):

    if request.user.is_superuser:
        return redirect('/admin/')

    if not hasattr(request.user, 'userprofile'):
        return redirect('home')

    if request.user.userprofile.role != 'OWNER':
        return redirect_user(request.user)

    if request.method == 'POST':
        form = BikeForm(request.POST, request.FILES)

        if form.is_valid():
            bike = form.save(commit=False)

            bike.owner = request.user.userprofile
            bike.approval_status = 'PENDING'
            bike.is_active = True

            bike.save()

            return redirect('owner_dashboard')

    else:
        form = BikeForm()

    return render(
        request,
        'accounts/add_bike.html',
        {'form': form}
    )
