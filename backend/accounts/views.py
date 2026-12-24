
from django.contrib.auth.models import User
from django.db import transaction
from .forms import RegisterForm
from .models import UserProfile
from django.contrib.auth import authenticate, login,logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect


def register(request):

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

            return redirect('/')

    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {'form': form})





def user_login(request):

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
            return redirect('/')

        else:
            return render(request, 'accounts/login.html', {
                'error': 'Invalid username or password'
            })

    return render(request, 'accounts/login.html')


#home page..

@login_required
def home(request):
    profile = request.user.userprofile

    if profile.role == 'OWNER':
        return redirect('owner_dashboard')

    elif profile.role == 'CUSTOMER':
        return redirect('customer_dashboard')

    return render(request, 'accounts/home.html', {
        'profile': profile
    })



def user_logout(request):
    logout(request)
    return redirect('login')



@login_required
def owner_dashboard(request):

    profile = request.user.userprofile

    if profile.role != 'OWNER':
        return redirect('home')

    return render(request, 'accounts/owner_dashboard.html')


@login_required
def customer_dashboard(request):

    profile = request.user.userprofile

    if profile.role != 'CUSTOMER':
        return redirect('home')

    return render(request, 'accounts/customer_dashboard.html')