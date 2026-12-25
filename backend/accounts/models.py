
from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):

    ROLE_CHOICES = [
        ('OWNER', 'Bike Owner'),
        ('CUSTOMER', 'Customer'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES
    )

    phone = models.CharField(max_length=15)
    address = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username


class Bike(models.Model):

    CATEGORY_CHOICES = [
        ('SPORTS', 'Sports'),
        ('CRUISER', 'Cruiser'),
        ('SCOOTER', 'Scooter'),
        ('ELECTRIC', 'Electric'),
        ('STANDARD', 'Standard'),
    ]

    APPROVAL_CHOICES = [
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]

    owner = models.ForeignKey(
        UserProfile,
        on_delete=models.CASCADE,
        related_name='bikes'
    )

    bike_name = models.CharField(max_length=100)
    brand = models.CharField(max_length=100)
    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES
    )

    model_year = models.PositiveIntegerField()
    mileage = models.DecimalField(max_digits=6, decimal_places=2)

    rent_per_day = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    security_deposit = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    location = models.CharField(max_length=150)
    description = models.TextField()

    image = models.ImageField(
        upload_to='bikes/',
        blank=True,
        null=True
    )

    approval_status = models.CharField(
        max_length=20,
        choices=APPROVAL_CHOICES,
        default='PENDING'
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.brand} {self.bike_name}"



class Booking(models.Model):

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('CONFIRMED', 'Confirmed'),
        ('REJECTED', 'Rejected'),
        ('CANCELLED', 'Cancelled'),
        ('COMPLETED', 'Completed'),
    ]

    bike = models.ForeignKey(
        Bike,
        on_delete=models.CASCADE,
        related_name='bookings'
    )

    customer = models.ForeignKey(
        UserProfile,
        on_delete=models.CASCADE,
        related_name='customer_bookings'
    )

    start_date = models.DateField()
    end_date = models.DateField()

    total_days = models.PositiveIntegerField()

    rent_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    security_deposit = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Booking #{self.id} - {self.bike.bike_name}"

    class Meta:
        ordering = ['-created_at']

class Review(models.Model):
    booking = models.OneToOneField(
        Booking,
        on_delete=models.CASCADE,
        related_name='review'
    )
    rating = models.PositiveSmallIntegerField()
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Review - {self.booking.bike.bike_name} ({self.rating}/5)"