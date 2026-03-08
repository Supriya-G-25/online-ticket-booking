from django.db import models
from django.contrib.auth.models import User
from transport.models import RouteSchedule, Seat
import uuid


class Booking(models.Model):
    """Model for ticket bookings"""
    BOOKING_STATUS = [
        ('BOOKED', 'Booked'),
        ('CANCELLED', 'Cancelled'),
        ('COMPLETED', 'Completed'),
        ('WAITING', 'Waiting List'),
    ]
    
    ticket_id = models.CharField(max_length=50, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    route_schedule = models.ForeignKey(RouteSchedule, on_delete=models.CASCADE, related_name='bookings')
    seat = models.ForeignKey(Seat, on_delete=models.SET_NULL, null=True, blank=True)
    passenger_name = models.CharField(max_length=100)
    passenger_phone = models.CharField(max_length=15)
    passenger_email = models.EmailField()
    passenger_age = models.IntegerField()
    status = models.CharField(max_length=20, choices=BOOKING_STATUS, default='BOOKED')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    paid = models.BooleanField(default=False)
    payment_id = models.CharField(max_length=100, blank=True)
    has_generated_qr = models.BooleanField(default=False)
    booking_date = models.DateTimeField(auto_now_add=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'bookings'
        ordering = ['-booking_date']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['ticket_id']),
            models.Index(fields=['route_schedule']),
        ]
    
    def __str__(self):
        return f"Booking {self.ticket_id} - {self.passenger_name}"
    
    def save(self, *args, **kwargs):
        if not self.ticket_id:
            self.ticket_id = f"TKT-{uuid.uuid4().hex[:10].upper()}"
        super().save(*args, **kwargs)


class WaitingList(models.Model):
    """Model for managing waiting list when seats are full"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='waiting_list')
    route_schedule = models.ForeignKey(RouteSchedule, on_delete=models.CASCADE, related_name='waiting_list')
    passenger_name = models.CharField(max_length=100)
    passenger_phone = models.CharField(max_length=15)
    passenger_email = models.EmailField()
    passenger_age = models.IntegerField()
    position = models.IntegerField()
    status = models.CharField(
        max_length=20,
        choices=[
            ('WAITING', 'Waiting'),
            ('CONFIRMED', 'Confirmed'),
            ('CANCELLED', 'Cancelled'),
        ],
        default='WAITING'
    )
    added_at = models.DateTimeField(auto_now_add=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    confirmed_booking = models.OneToOneField(
        Booking,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='waiting_list_entry'
    )
    
    class Meta:
        db_table = 'waiting_list'
        ordering = ['position']
        unique_together = ('user', 'route_schedule')
        indexes = [
            models.Index(fields=['route_schedule', 'status']),
        ]
    
    def __str__(self):
        return f"WL#{self.position} - {self.passenger_name} - {self.route_schedule}"


class Ticket(models.Model):
    """Model for ticket details with QR code and PDF"""
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='ticket')
    qr_code = models.ImageField(upload_to='qr_codes/', null=True, blank=True)
    pdf_file = models.FileField(upload_to='tickets/', null=True, blank=True)
    generated_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'tickets'
    
    def __str__(self):
        return f"Ticket for {self.booking.ticket_id}"


class BillingAddress(models.Model):
    """Model for billing address"""
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='billing_address')
    full_name = models.CharField(max_length=100)
    address_line1 = models.CharField(max_length=255)
    address_line2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=100, default='India')
    
    class Meta:
        db_table = 'billing_addresses'
    
    def __str__(self):
        return f"Billing for {self.booking.ticket_id}"


class Payment(models.Model):
    """Model for payment transactions"""
    PAYMENT_STATUS = [
        ('PENDING', 'Pending'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
        ('REFUNDED', 'Refunded'),
    ]
    
    PAYMENT_METHOD = [
        ('CARD', 'Credit/Debit Card'),
        ('UPI', 'UPI'),
        ('NETBANKING', 'Net Banking'),
        ('WALLET', 'Digital Wallet'),
    ]
    
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='payment')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='INR')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD)
    status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='PENDING')
    transaction_id = models.CharField(max_length=100, unique=True, blank=True)
    payment_gateway_response = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'payments'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Payment {self.transaction_id} - {self.status}"


class Review(models.Model):
    """Model for user reviews of transport"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='reviews')
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'reviews'
        ordering = ['-created_at']
        unique_together = ('user', 'booking')
    
    def __str__(self):
        return f"{self.user.username} - {self.rating} stars"
