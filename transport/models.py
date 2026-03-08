from django.db import models


class TransportType(models.Model):
    """Model for transport types"""
    TRANSPORT_CHOICES = [
        ('BUS', 'Bus'),
        ('TRAIN', 'Train'),
        ('FLIGHT', 'Flight'),
    ]
    
    name = models.CharField(max_length=10, choices=TRANSPORT_CHOICES, unique=True)
    
    class Meta:
        db_table = 'transport_types'
    
    def __str__(self):
        return self.get_name_display()


class Transport(models.Model):
    """Model for transport (buses, trains, flights)"""
    transport_type = models.ForeignKey(TransportType, on_delete=models.CASCADE, related_name='transports')
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    operator_name = models.CharField(max_length=100)
    total_seats = models.IntegerField()
    base_price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='transports/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'transports'
        ordering = ['-created_at']
    
    def __str__(self):
        # transport_type is a ForeignKey to TransportType; use its string
        # representation (which already returns the human-readable name)
        return f"{self.name} ({self.transport_type})"
    
    def available_seats(self):
        """Get count of available seats"""
        from booking.models import Booking
        booked_count = Booking.objects.filter(
            route_schedule__transport=self,
            status='BOOKED'
        ).count()
        return self.total_seats - booked_count


class Route(models.Model):
    """Model for transport routes"""
    source_city = models.CharField(max_length=100)
    destination_city = models.CharField(max_length=100)
    distance = models.IntegerField(help_text="Distance in kilometers")
    
    class Meta:
        db_table = 'routes'
        unique_together = ('source_city', 'destination_city')
        ordering = ['source_city', 'destination_city']
    
    def __str__(self):
        return f"{self.source_city} → {self.destination_city}"


class RouteSchedule(models.Model):
    """Model for transport schedule on specific routes"""
    transport = models.ForeignKey(Transport, on_delete=models.CASCADE, related_name='schedules')
    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name='schedules')
    departure_time = models.DateTimeField()
    arrival_time = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'route_schedules'
        ordering = ['departure_time']
    
    def __str__(self):
        return f"{self.transport.name} - {self.route} on {self.departure_time.date()}"
    
    def available_seats_count(self):
        """Get count of available seats for this schedule"""
        from booking.models import Booking
        booked_count = Booking.objects.filter(
            route_schedule=self,
            status='BOOKED'
        ).count()
        return self.transport.total_seats - booked_count


class Seat(models.Model):
    """Model for managing seats in transport"""
    SEAT_STATUS = [
        ('AVAILABLE', 'Available'),
        ('BOOKED', 'Booked'),
        ('BLOCKED', 'Blocked'),
    ]
    
    route_schedule = models.ForeignKey(RouteSchedule, on_delete=models.CASCADE, related_name='seats')
    seat_number = models.CharField(max_length=10)
    status = models.CharField(max_length=20, choices=SEAT_STATUS, default='AVAILABLE')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'seats'
        unique_together = ('route_schedule', 'seat_number')
        ordering = ['seat_number']
    
    def __str__(self):
        return f"Seat {self.seat_number} - {self.get_status_display()}"
