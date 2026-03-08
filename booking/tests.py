from django.test import TestCase, Client
from django.contrib.auth.models import User
from booking.models import Booking, Seat, Payment
from transport.models import TransportType, Transport, Route, RouteSchedule
from datetime import timedelta
from django.utils import timezone


class BookingModelTest(TestCase):
    """Test Booking model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        self.transport_type = TransportType.objects.create(name='BUS')
        self.transport = Transport.objects.create(
            transport_type=self.transport_type,
            name='Express',
            operator_name='Operator',
            total_seats=50,
            base_price=500.00
        )
        
        self.route = Route.objects.create(
            source_city='Delhi',
            destination_city='Mumbai',
            distance=1400
        )
        
        now = timezone.now()
        self.schedule = RouteSchedule.objects.create(
            transport=self.transport,
            route=self.route,
            departure_time=now,
            arrival_time=now + timedelta(hours=5)
        )
        
        self.seat = Seat.objects.create(
            route_schedule=self.schedule,
            seat_number='A1',
            status='AVAILABLE'
        )
    
    def test_create_booking(self):
        """Test creating a booking"""
        booking = Booking.objects.create(
            user=self.user,
            route_schedule=self.schedule,
            seat=self.seat,
            passenger_name='John Doe',
            passenger_phone='9876543210',
            passenger_email='john@example.com',
            passenger_age=30,
            price=500.00,
            status='BOOKED',
            paid=False
        )
        
        self.assertEqual(booking.passenger_name, 'John Doe')
        self.assertEqual(booking.passenger_age, 30)
        self.assertEqual(booking.status, 'BOOKED')
        self.assertFalse(booking.paid)
    
    def test_booking_string(self):
        """Test Booking __str__ method"""
        booking = Booking.objects.create(
            user=self.user,
            route_schedule=self.schedule,
            seat=self.seat,
            passenger_name='John Doe',
            passenger_phone='9876543210',
            passenger_email='john@example.com',
            passenger_age=30,
            price=500.00
        )
        
        result = str(booking)
        self.assertIn('John Doe', result)
    
    def test_booking_status_choices(self):
        """Test booking status choices"""
        choices = dict(Booking._meta.get_field('status').choices)
        self.assertIn('BOOKED', choices)
        self.assertIn('COMPLETED', choices)
        self.assertIn('CANCELLED', choices)


class PaymentModelTest(TestCase):
    """Test Payment model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        
        self.transport_type = TransportType.objects.create(name='BUS')
        self.transport = Transport.objects.create(
            transport_type=self.transport_type,
            name='Express',
            operator_name='Operator',
            total_seats=50,
            base_price=500.00
        )
        
        self.route = Route.objects.create(
            source_city='Delhi',
            destination_city='Mumbai',
            distance=1400
        )
        
        now = timezone.now()
        self.schedule = RouteSchedule.objects.create(
            transport=self.transport,
            route=self.route,
            departure_time=now,
            arrival_time=now + timedelta(hours=5)
        )
        
        self.seat = Seat.objects.create(
            route_schedule=self.schedule,
            seat_number='A1',
            status='AVAILABLE'
        )
        
        self.booking = Booking.objects.create(
            user=self.user,
            route_schedule=self.schedule,
            seat=self.seat,
            passenger_name='John Doe',
            passenger_phone='9876543210',
            passenger_email='john@example.com',
            passenger_age=30,
            price=500.00
        )
    
    def test_create_payment(self):
        """Test creating a payment"""
        payment = Payment.objects.create(
            booking=self.booking,
            amount=500.00,
            payment_method='UPI',
            status='COMPLETED',
            transaction_id='TXN123456'
        )
        
        self.assertEqual(payment.amount, 500.00)
        self.assertEqual(payment.payment_method, 'UPI')
        self.assertEqual(payment.status, 'COMPLETED')


class BookingViewTest(TestCase):
    """Test booking views"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        
        self.transport_type = TransportType.objects.create(name='BUS')
        self.transport = Transport.objects.create(
            transport_type=self.transport_type,
            name='Express',
            operator_name='Operator',
            total_seats=50,
            base_price=500.00
        )
        
        self.route = Route.objects.create(
            source_city='Delhi',
            destination_city='Mumbai',
            distance=1400
        )
        
        now = timezone.now()
        self.schedule = RouteSchedule.objects.create(
            transport=self.transport,
            route=self.route,
            departure_time=now + timedelta(days=1),
            arrival_time=now + timedelta(days=1, hours=5)
        )
    
    def test_select_seats_page_requires_login(self):
        """Test select seats page requires login"""
        response = self.client.get(f'/booking/select-seats/{self.schedule.id}/')
        self.assertEqual(response.status_code, 302)  # Redirect to login
    
    def test_select_seats_page_loads_for_logged_in_user(self):
        """Test select seats page loads for authenticated user"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(f'/booking/select-seats/{self.schedule.id}/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'booking/select_seats.html')
    
    def test_booking_history_requires_login(self):
        """Test booking history requires login"""
        response = self.client.get('/booking/history/')
        self.assertEqual(response.status_code, 302)
    
    def test_booking_history_loads_for_logged_in_user(self):
        """Test booking history loads for authenticated user"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get('/booking/history/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'booking/booking_history.html')


class SeatBookingTest(TestCase):
    """Test seat booking functionality"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        
        self.transport_type = TransportType.objects.create(name='BUS')
        self.transport = Transport.objects.create(
            transport_type=self.transport_type,
            name='Express',
            operator_name='Operator',
            total_seats=50,
            base_price=500.00
        )
        
        self.route = Route.objects.create(
            source_city='Delhi',
            destination_city='Mumbai',
            distance=1400
        )
        
        now = timezone.now()
        self.schedule = RouteSchedule.objects.create(
            transport=self.transport,
            route=self.route,
            departure_time=now + timedelta(days=1),
            arrival_time=now + timedelta(days=1, hours=5)
        )
        
        self.seat = Seat.objects.create(
            route_schedule=self.schedule,
            seat_number='A1',
            status='AVAILABLE'
        )
    
    def test_seat_becomes_booked(self):
        """Test seat status changes when booked"""
        self.assertEqual(self.seat.status, 'AVAILABLE')
        
        self.seat.status = 'BOOKED'
        self.seat.save()
        
        self.seat.refresh_from_db()
        self.assertEqual(self.seat.status, 'BOOKED')
    
    def test_available_seats_count(self):
        """Test available seats counting"""
        initial_count = self.schedule.available_seats_count()
        self.assertEqual(initial_count, 50)
        
        # Book a seat
        self.seat.status = 'BOOKED'
        self.seat.save()
        
        updated_count = self.schedule.available_seats_count()
        self.assertEqual(updated_count, 49)
