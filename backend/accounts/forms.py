
from django import forms
from django.contrib.auth.models import User
from django.utils import timezone

from .models import UserProfile, Bike, Booking,Review


class RegisterForm(forms.ModelForm):

    password = forms.CharField(
        widget=forms.PasswordInput()
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput()
    )

    role = forms.ChoiceField(
        choices=UserProfile.ROLE_CHOICES
    )

    class Meta:
        model = User
        fields = ['username', 'email']

    def clean(self):
        cleaned_data = super().clean()

        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")

        return cleaned_data


class BikeForm(forms.ModelForm):

    class Meta:
        model = Bike

        fields = [
            'bike_name',
            'brand',
            'category',
            'model_year',
            'mileage',
            'rent_per_day',
            'security_deposit',
            'location',
            'description',
            'image',
        ]

        widgets = {
            'bike_name': forms.TextInput(attrs={
                'placeholder': 'e.g. Classic 350'
            }),

            'brand': forms.TextInput(attrs={
                'placeholder': 'e.g. Royal Enfield'
            }),

            'model_year': forms.NumberInput(attrs={
                'placeholder': 'e.g. 2024'
            }),

            'mileage': forms.NumberInput(attrs={
                'placeholder': 'e.g. 35'
            }),

            'rent_per_day': forms.NumberInput(attrs={
                'placeholder': 'e.g. 899'
            }),

            'security_deposit': forms.NumberInput(attrs={
                'placeholder': 'e.g. 2000'
            }),

            'location': forms.TextInput(attrs={
                'placeholder': 'e.g. Pune'
            }),

            'description': forms.Textarea(attrs={
                'placeholder': 'Describe your bike...',
                'rows': 4
            }),
        }


# Booking Form
class BookingForm(forms.ModelForm):

    class Meta:
        model = Booking

        fields = [
            'start_date',
            'end_date',
        ]

        widgets = {
            'start_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control'
            }),

            'end_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control'
            }),
        }

    def clean(self):
        cleaned_data = super().clean()

        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')

        today = timezone.localdate()

        if start_date and start_date < today:
            self.add_error(
                'start_date',
                'Pickup date cannot be in the past.'
            )

        if start_date and end_date and end_date < start_date:
            self.add_error(
                'end_date',
                'Return date must be after or equal to pickup date.'
            )

        return cleaned_data

class OwnerProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['phone', 'address']
        widgets = {
            'phone': forms.TextInput(attrs={
                'placeholder': 'Enter phone number'
            }),
            'address': forms.Textarea(attrs={
                'placeholder': 'Enter your address',
                'rows': 3
            }),
        }


class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email']
        widgets = {
            'username': forms.TextInput(attrs={
                'placeholder': 'Enter username'
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': 'Enter email address'
            }),
        }




class ReviewForm(forms.ModelForm):

    rating = forms.ChoiceField(
        choices=[
            (5, '⭐⭐⭐⭐⭐ Excellent'),
            (4, '⭐⭐⭐⭐ Very Good'),
            (3, '⭐⭐⭐ Good'),
            (2, '⭐⭐ Fair'),
            (1, '⭐ Poor'),
        ]
    )

    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={
                'placeholder': 'Share your experience...',
                'rows': 4
            }),
        }