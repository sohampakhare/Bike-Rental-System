
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q,Sum,Avg
from django.shortcuts import render, redirect, get_object_or_404

from .models import UserProfile, Bike, Booking, Review
from .forms import RegisterForm, BikeForm, BookingForm, OwnerProfileForm,UserUpdateForm,ReviewForm
from django.views.decorators.http import require_POST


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

    return render(request, 'accounts/home.html', {
        'bikes': bikes
    })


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

    owner_bikes = Bike.objects.filter(
        owner=request.user.userprofile
    )

    owner_bookings = Booking.objects.filter(
        bike__owner=request.user.userprofile
    )

    context = {
        'total_bikes': owner_bikes.count(),

        'active_bikes': owner_bikes.filter(
            is_active=True
        ).count(),

        'pending_requests': owner_bookings.filter(
            status='PENDING'
        ).count(),

        'total_earnings': owner_bookings.filter(
            status='COMPLETED'
        ).aggregate(
            total=Sum('rent_amount')
        )['total'] or 0,
    }

    return render(
        request,
        'accounts/owner_dashboard.html',
        context
    )


# My Bikes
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


# Add New Bike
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


# Edit Bike
@login_required
def edit_bike(request, pk):

    if request.user.is_superuser:
        return redirect('/admin/')

    if not hasattr(request.user, 'userprofile'):
        return redirect('home')

    if request.user.userprofile.role != 'OWNER':
        return redirect_user(request.user)

    bike = get_object_or_404(
        Bike,
        pk=pk,
        owner=request.user.userprofile
    )

    if request.method == 'POST':

        form = BikeForm(
            request.POST,
            request.FILES,
            instance=bike
        )

        if form.is_valid():

            updated_bike = form.save(commit=False)
            updated_bike.approval_status = 'PENDING'
            updated_bike.save()

            return redirect('my_bikes')

    else:
        form = BikeForm(instance=bike)

    return render(
        request,
        'accounts/edit_bike.html',
        {
            'form': form,
            'bike': bike
        }
    )


# Delete Bike
@login_required
@require_POST
def delete_bike(request, pk):

    if request.user.is_superuser:
        return redirect('/admin/')

    if not hasattr(request.user, 'userprofile'):
        return redirect('home')

    if request.user.userprofile.role != 'OWNER':
        return redirect_user(request.user)

    bike = get_object_or_404(
        Bike,
        pk=pk,
        owner=request.user.userprofile
    )

    bike.delete()

    return redirect('my_bikes')

# Bike Details Page
def bike_detail(request, pk):

    bike = get_object_or_404(
        Bike,
        pk=pk,
        approval_status='APPROVED',
        is_active=True
    )

    reviews = Review.objects.filter(
        booking__bike=bike
    ).select_related(
        'booking__customer__user'
    ).order_by('-created_at')

    average_rating = reviews.aggregate(
        average=Avg('rating')
    )['average'] or 0

    context = {
        'bike': bike,
        'reviews': reviews,
        'average_rating': round(average_rating, 1),
        'total_reviews': reviews.count(),
    }

    return render(
        request,
        'accounts/bike_detail.html',
        context
    )


# Create Bike Booking
@login_required
def create_booking(request, pk):

    if request.user.is_superuser:
        return redirect('/admin/')

    if not hasattr(request.user, 'userprofile'):
        return redirect('home')

    if request.user.userprofile.role != 'CUSTOMER':
        return redirect_user(request.user)

    bike = get_object_or_404(
        Bike,
        pk=pk,
        approval_status='APPROVED',
        is_active=True
    )

    # Customer cannot book their own bike
    if bike.owner == request.user.userprofile:
        return redirect('home')

    if request.method == 'POST':

        form = BookingForm(request.POST)

        if form.is_valid():

            start_date = form.cleaned_data['start_date']
            end_date = form.cleaned_data['end_date']

            try:
                with transaction.atomic():

                    # Lock bike row to prevent simultaneous bookings
                    locked_bike = Bike.objects.select_for_update().get(
                        pk=pk,
                        approval_status='APPROVED',
                        is_active=True
                    )

                    # Check overlapping bookings
                    overlapping_booking = Booking.objects.filter(
                        bike=locked_bike,
                        status__in=['PENDING', 'CONFIRMED'],
                        start_date__lte=end_date,
                        end_date__gte=start_date
                    ).exists()

                    if overlapping_booking:

                        form.add_error(
                            None,
                            'Sorry! This bike is already booked for these dates.'
                        )

                    else:

                        total_days = (end_date - start_date).days + 1

                        rent_amount = (
                            locked_bike.rent_per_day * total_days
                        )

                        security_deposit = locked_bike.security_deposit

                        total_amount = rent_amount + security_deposit

                        booking = form.save(commit=False)

                        booking.bike = locked_bike
                        booking.customer = request.user.userprofile
                        booking.total_days = total_days
                        booking.rent_amount = rent_amount
                        booking.security_deposit = security_deposit
                        booking.total_amount = total_amount

                        booking.save()

                        return redirect('customer_dashboard')

            except Bike.DoesNotExist:
                return redirect('home')

    else:
        form = BookingForm()

    return render(
        request,
        'accounts/create_booking.html',
        {
            'form': form,
            'bike': bike
        }
    )



# Owner Booking Requests
@login_required
def owner_booking_requests(request):

    if request.user.is_superuser:
        return redirect('/admin/')

    if not hasattr(request.user, 'userprofile'):
        return redirect('home')

    if request.user.userprofile.role != 'OWNER':
        return redirect_user(request.user)

    bookings = Booking.objects.filter(
        bike__owner=request.user.userprofile
    ).select_related(
        'bike',
        'customer__user'
    ).order_by('-created_at')

    context = {
        'bookings': bookings,
        'total_requests': bookings.filter(status='PENDING').count(),
    }

    return render(
        request,
        'accounts/owner_booking_requests.html',
        context
    )

# Accept Booking Request
@login_required
@require_POST
def accept_booking(request, pk):

    if request.user.is_superuser:
        return redirect('/admin/')

    if not hasattr(request.user, 'userprofile'):
        return redirect('home')

    if request.user.userprofile.role != 'OWNER':
        return redirect_user(request.user)

    booking = get_object_or_404(
        Booking,
        pk=pk,
        bike__owner=request.user.userprofile
    )

    if booking.status == 'PENDING':
        booking.status = 'CONFIRMED'
        booking.save(update_fields=['status'])

    return redirect('owner_booking_requests')


# Reject Booking Request
@login_required
@require_POST
def reject_booking(request, pk):

    if request.user.is_superuser:
        return redirect('/admin/')

    if not hasattr(request.user, 'userprofile'):
        return redirect('home')

    if request.user.userprofile.role != 'OWNER':
        return redirect_user(request.user)

    booking = get_object_or_404(
        Booking,
        pk=pk,
        bike__owner=request.user.userprofile
    )

    if booking.status == 'PENDING':
        booking.status = 'REJECTED'
        booking.save(update_fields=['status'])

    return redirect('owner_booking_requests')

# Owner Rental History
@login_required
def owner_rental_history(request):

    if request.user.is_superuser:
        return redirect('/admin/')

    if not hasattr(request.user, 'userprofile'):
        return redirect('home')

    if request.user.userprofile.role != 'OWNER':
        return redirect_user(request.user)

    bookings = Booking.objects.filter(
        bike__owner=request.user.userprofile
    ).exclude(
        status='PENDING'
    ).select_related(
        'bike',
        'customer__user'
    ).order_by('-created_at')

    context = {
        'bookings': bookings,
        'total_bookings': bookings.count(),
        'completed_bookings': bookings.filter(status='COMPLETED').count(),
        'confirmed_bookings': bookings.filter(status='CONFIRMED').count(),
    }

    return render(
        request,
        'accounts/owner_rental_history.html',
        context
    )

@login_required
def owner_profile(request):

    if request.user.is_superuser:
        return redirect('/admin/')

    if not hasattr(request.user, 'userprofile'):
        return redirect('home')

    if request.user.userprofile.role != 'OWNER':
        return redirect_user(request.user)

    profile = request.user.userprofile

    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = OwnerProfileForm(request.POST, instance=profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            return redirect('owner_profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = OwnerProfileForm(instance=profile)

    context = {
        'user_form': user_form,
        'profile_form': profile_form,
    }

    return render(request, 'accounts/owner_profile.html', context)

@login_required
def customer_profile(request):

    if request.user.is_superuser:
        return redirect('/admin/')

    if not hasattr(request.user, 'userprofile'):
        return redirect('home')

    if request.user.userprofile.role != 'CUSTOMER':
        return redirect_user(request.user)

    profile = request.user.userprofile

    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = OwnerProfileForm(request.POST, instance=profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            return redirect('customer_profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = OwnerProfileForm(instance=profile)

    context = {
        'user_form': user_form,
        'profile_form': profile_form,
    }

    return render(request, 'accounts/customer_profile.html', context)

@login_required
def customer_bookings(request):

    if request.user.is_superuser:
        return redirect('/admin/')

    if not hasattr(request.user, 'userprofile'):
        return redirect('home')

    if request.user.userprofile.role != 'CUSTOMER':
        return redirect_user(request.user)

    bookings = Booking.objects.filter(
        customer=request.user.userprofile
    ).select_related(
        'bike', 'bike__owner'
    ).order_by('-created_at')

    context = {
        'bookings': bookings,
        'total_bookings': bookings.count(),
        'pending_bookings': bookings.filter(status='PENDING').count(),
        'confirmed_bookings': bookings.filter(status='CONFIRMED').count(),
        'completed_bookings': bookings.filter(status='COMPLETED').count(),
    }

    return render(request, 'accounts/customer_bookings.html', context)

@login_required
@require_POST
def cancel_booking(request, pk):

    if request.user.is_superuser:
        return redirect('/admin/')

    if not hasattr(request.user, 'userprofile'):
        return redirect('home')

    if request.user.userprofile.role != 'CUSTOMER':
        return redirect_user(request.user)

    booking = get_object_or_404(
        Booking,
        pk=pk,
        customer=request.user.userprofile
    )

    if booking.status == 'PENDING':
        booking.status = 'CANCELLED'
        booking.save(update_fields=['status'])

    return redirect('customer_bookings')

@login_required
@require_POST
def submit_review(request, pk):

    if request.user.is_superuser:
        return redirect('/admin/')

    if not hasattr(request.user, 'userprofile'):
        return redirect('home')

    if request.user.userprofile.role != 'CUSTOMER':
        return redirect_user(request.user)

    booking = get_object_or_404(
        Booking,
        pk=pk,
        customer=request.user.userprofile,
        status='COMPLETED'
    )

    if Review.objects.filter(booking=booking).exists():
        return redirect('customer_bookings')

    form = ReviewForm(request.POST)

    if form.is_valid():
        review = form.save(commit=False)
        review.booking = booking
        review.save()

    return redirect('customer_bookings')

@login_required
@require_POST
def complete_booking(request, pk):

    if request.user.is_superuser:
        return redirect('/admin/')

    if not hasattr(request.user, 'userprofile'):
        return redirect('home')

    if request.user.userprofile.role != 'OWNER':
        return redirect_user(request.user)

    booking = get_object_or_404(
        Booking,
        pk=pk,
        bike__owner=request.user.userprofile,
        status='CONFIRMED'
    )

    booking.status = 'COMPLETED'
    booking.save(update_fields=['status'])

    return redirect('owner_rental_history')


@login_required
def admin_dashboard(request):

    if not request.user.is_superuser:
        return redirect_user(request.user)

    total_users = User.objects.count()

    total_owners = UserProfile.objects.filter(role='OWNER').count()
    total_customers = UserProfile.objects.filter(role='CUSTOMER').count()

    total_bikes = Bike.objects.count()
    approved_bikes = Bike.objects.filter(approval_status='APPROVED').count()
    pending_bikes = Bike.objects.filter(approval_status='PENDING').count()

    total_bookings = Booking.objects.count()
    pending_bookings = Booking.objects.filter(status='PENDING').count()
    confirmed_bookings = Booking.objects.filter(status='CONFIRMED').count()
    completed_bookings = Booking.objects.filter(status='COMPLETED').count()

    total_revenue = Booking.objects.filter(
        status='COMPLETED'
    ).aggregate(total=Sum('rent_amount'))['total'] or 0

    context = {
        'total_users': total_users,
        'total_owners': total_owners,
        'total_customers': total_customers,
        'total_bikes': total_bikes,
        'approved_bikes': approved_bikes,
        'pending_bikes': pending_bikes,
        'total_bookings': total_bookings,
        'pending_bookings': pending_bookings,
        'confirmed_bookings': confirmed_bookings,
        'completed_bookings': completed_bookings,
        'total_revenue': total_revenue,
    }

    return render(request, 'accounts/admin_dashboard.html', context)