from django.test import TestCase
from transport.models import TransportType, Transport, Route, RouteSchedule, Seat
from datetime import datetime, timedelta
from django.utils import timezone


class TransportTypeModelTest(TestCase):
    """Test TransportType model"""
    
    def test_create_transport_type(self):
        """Test creating transport type"""
        tt = TransportType.objects.create(name='BUS')
        self.assertEqual(tt.name, 'BUS')
        self.assertEqual(str(tt), 'Bus')
    
    def test_transport_type_choices(self):
        """Test transport type choices"""
        choices = dict(TransportType.TRANSPORT_CHOICES)
        self.assertIn('BUS', choices)
        self.assertIn('TRAIN', choices)
        self.assertIn('FLIGHT', choices)


class TransportModelTest(TestCase):
    """Test Transport model"""
    
    def setUp(self):
        self.transport_type = TransportType.objects.create(name='BUS')
        self.transport = Transport.objects.create(
            transport_type=self.transport_type,
            name='City Express',
            operator_name='Express Ltd',
            total_seats=50,
            base_price=500.00
        )
    
    def test_create_transport(self):
        """Test creating transport"""
        self.assertEqual(self.transport.name, 'City Express')
        self.assertEqual(self.transport.total_seats, 50)
        self.assertEqual(float(self.transport.base_price), 500.00)
    
    def test_transport_string(self):
        """Test Transport __str__ method"""
        self.assertEqual(str(self.transport), 'City Express (Bus)')
    
    def test_transport_is_active(self):
        """Test transport is active by default"""
        self.assertTrue(self.transport.is_active)


class RouteModelTest(TestCase):
    """Test Route model"""
    
    def setUp(self):
        self.route = Route.objects.create(
            source_city='Delhi',
            destination_city='Mumbai',
            distance=1400
        )
    
    def test_create_route(self):
        """Test creating route"""
        self.assertEqual(self.route.source_city, 'Delhi')
        self.assertEqual(self.route.destination_city, 'Mumbai')
        self.assertEqual(self.route.distance, 1400)
    
    def test_route_string(self):
        """Test Route __str__ method"""
        self.assertEqual(str(self.route), 'Delhi → Mumbai')
    
    def test_route_unique_constraint(self):
        """Test route source-destination uniqueness"""
        # Create another route (different destination)
        route2 = Route.objects.create(
            source_city='Delhi',
            destination_city='Bangalore',
            distance=2000
        )
        # This should succeed since destination is different
        self.assertNotEqual(route2.id, self.route.id)


class RouteScheduleModelTest(TestCase):
    """Test RouteSchedule model"""
    
    def setUp(self):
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
    
    def test_create_schedule(self):
        """Test creating route schedule"""
        self.assertEqual(self.schedule.transport, self.transport)
        self.assertEqual(self.schedule.route, self.route)
        self.assertTrue(self.schedule.is_active)
    
    def test_schedule_string(self):
        """Test RouteSchedule __str__ method"""
        result = str(self.schedule)
        self.assertIn('Express', result)
        self.assertIn('Delhi', result)
    
    def test_available_seats_count(self):
        """Test available seats count"""
        count = self.schedule.available_seats_count()
        self.assertEqual(count, 50)


class SeatModelTest(TestCase):
    """Test Seat model"""
    
    def setUp(self):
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
    
    def test_create_seat(self):
        """Test creating seat"""
        self.assertEqual(self.seat.seat_number, 'A1')
        self.assertEqual(self.seat.status, 'AVAILABLE')
    
    def test_seat_status_choices(self):
        """Test seat status choices"""
        choices = dict(Seat.SEAT_STATUS)
        self.assertIn('AVAILABLE', choices)
        self.assertIn('BOOKED', choices)
        self.assertIn('BLOCKED', choices)
    
    def test_seat_string(self):
        """Test Seat __str__ method"""
        self.assertEqual(str(self.seat), 'Seat A1 - Available')
    
    def test_seat_unique_constraint(self):
        """Test seat uniqueness per schedule"""
        with self.assertRaises(Exception):
            Seat.objects.create(
                route_schedule=self.schedule,
                seat_number='A1',
                status='AVAILABLE'
            )


class SearchFunctionalityTest(TestCase):
    """Test search functionality"""
    
    def setUp(self):
        self.client = self.client_class()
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
    
    def test_home_page_loads(self):
        """Test home page loads"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
