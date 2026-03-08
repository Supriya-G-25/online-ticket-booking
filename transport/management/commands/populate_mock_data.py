from django.core.management.base import BaseCommand
from transport.models import Transport, TransportType, Route, RouteSchedule, Seat
from django.utils import timezone
from datetime import time, timedelta
import random

class Command(BaseCommand):
    help = 'Populate database with mock transport data'

    def handle(self, *args, **options):
        self.stdout.write('Creating mock transport data...')

        # Create transport types
        transport_types = {}
        for choice in TransportType.TRANSPORT_CHOICES:
            tt, created = TransportType.objects.get_or_create(name=choice[0])
            transport_types[choice[0]] = tt
            if created:
                self.stdout.write(f'Created transport type: {tt.name}')

        # Create transports
        transports_data = [
            {'name': 'Express Bus Service', 'type': 'BUS', 'operator': 'Greyhound', 'seats': 50, 'price': 25.00},
            {'name': 'City Train Line', 'type': 'TRAIN', 'operator': 'Amtrak', 'seats': 200, 'price': 45.00},
            {'name': 'Air Connect Airlines', 'type': 'FLIGHT', 'operator': 'Delta', 'seats': 150, 'price': 120.00},
            {'name': 'Luxury Coach', 'type': 'BUS', 'operator': 'Megabus', 'seats': 40, 'price': 35.00},
            {'name': 'High-Speed Rail', 'type': 'TRAIN', 'operator': 'Acela', 'seats': 300, 'price': 85.00},
            {'name': 'Sky Airlines', 'type': 'FLIGHT', 'operator': 'United', 'seats': 180, 'price': 150.00},
        ]

        transports = []
        for data in transports_data:
            transport, created = Transport.objects.get_or_create(
                name=data['name'],
                defaults={
                    'transport_type': transport_types[data['type']],
                    'operator_name': data['operator'],
                    'total_seats': data['seats'],
                    'base_price': data['price']
                }
            )
            transports.append(transport)
            if created:
                self.stdout.write(f'Created transport: {transport.name}')

        # Create routes
        routes_data = [
            # Bus routes
            {'source': 'New York', 'destination': 'Boston', 'distance': 215},
            {'source': 'Los Angeles', 'destination': 'San Francisco', 'distance': 383},
            {'source': 'Chicago', 'destination': 'Detroit', 'distance': 283},
            {'source': 'Miami', 'destination': 'Orlando', 'distance': 207},
            {'source': 'Seattle', 'destination': 'Portland', 'distance': 129},

            # Train routes
            {'source': 'New York', 'destination': 'Washington DC', 'distance': 226},
            {'source': 'Boston', 'destination': 'New York', 'distance': 215},
            {'source': 'Chicago', 'destination': 'Milwaukee', 'distance': 92},
            {'source': 'Los Angeles', 'destination': 'Las Vegas', 'distance': 270},
            {'source': 'San Francisco', 'destination': 'Sacramento', 'distance': 88},

            # Flight routes
            {'source': 'New York', 'destination': 'Los Angeles', 'distance': 2451},
            {'source': 'Chicago', 'destination': 'Miami', 'distance': 1197},
            {'source': 'Seattle', 'destination': 'New York', 'distance': 2422},
            {'source': 'Boston', 'destination': 'San Francisco', 'distance': 2706},
            {'source': 'Denver', 'destination': 'Las Vegas', 'distance': 628},
        ]

        routes = []
        for data in routes_data:
            route, created = Route.objects.get_or_create(
                source_city=data['source'],
                destination_city=data['destination'],
                defaults={'distance': data['distance']}
            )
            routes.append(route)
            if created:
                self.stdout.write(f'Created route: {route.source_city} -> {route.destination_city}')

        # Add Indian routes for mid-March (10-13)
        indian_routes = [
            {'source': 'Delhi', 'destination': 'Mumbai', 'distance': 1400},
            {'source': 'Mumbai', 'destination': 'Bangalore', 'distance': 980},
            {'source': 'Chennai', 'destination': 'Kolkata', 'distance': 1650},
            {'source': 'Hyderabad', 'destination': 'Pune', 'distance': 560},
            {'source': 'Jaipur', 'destination': 'Ahmedabad', 'distance': 480},
        ]
        for data in indian_routes:
            route, created = Route.objects.get_or_create(
                source_city=data['source'],
                destination_city=data['destination'],
                defaults={'distance': data['distance']}
            )
            if created:
                self.stdout.write(f'Created Indian route: {route.source_city} -> {route.destination_city}')
            if route not in routes:
                routes.append(route)

        # Create schedules
        base_date = timezone.now().date()
        schedules_data = []

        for route in routes:
            # Determine dates for schedules
            if route.source_city in [r['source'] for r in indian_routes] or route.destination_city in [r['destination'] for r in indian_routes]:
                # only March 10-13 of current year for Indian routes
                year = timezone.now().year
                departure_dates = [timezone.datetime(year, 3, d).date() for d in range(10, 14)]
            else:
                # default next 7 days
                departure_dates = [base_date + timedelta(days=off) for off in range(7)]

            for departure_date in departure_dates:
                # Different departure times based on transport type
                if route.source_city in ['New York', 'Boston', 'Chicago'] and route.destination_city in ['Los Angeles', 'San Francisco', 'Miami']:
                    # Long distance routes - morning and evening flights
                    departure_times = [time(6, 0), time(14, 30), time(19, 0)]
                elif route.distance < 200:  # Short routes - more frequent
                    departure_times = [time(7, 0), time(9, 30), time(12, 0), time(15, 30), time(18, 0), time(20, 30)]
                else:
                    # Medium routes
                    departure_times = [time(8, 0), time(13, 0), time(17, 30)]

                for dep_time in departure_times:
                    # Select appropriate transport for this route
                    suitable_transports = []
                    if route.distance < 500:  # Shorter routes can use buses
                        suitable_transports.extend([t for t in transports if t.transport_type.name == 'BUS'])
                    if route.distance < 1000:  # Medium routes can use trains
                        suitable_transports.extend([t for t in transports if t.transport_type.name == 'TRAIN'])
                    suitable_transports.extend([t for t in transports if t.transport_type.name == 'FLIGHT'])  # All routes can have flights

                    if suitable_transports:
                        transport = random.choice(suitable_transports)

                        # Calculate arrival time based on distance (rough estimate: 50 km/h for bus/train, 800 km/h for flight)
                        if transport.transport_type.name == 'FLIGHT':
                            hours_to_add = route.distance / 800
                        else:
                            hours_to_add = route.distance / 50

                        departure_datetime = timezone.datetime.combine(departure_date, dep_time, tzinfo=timezone.get_current_timezone())
                        arrival_datetime = departure_datetime + timedelta(hours=hours_to_add)

                        schedule, created = RouteSchedule.objects.get_or_create(
                            route=route,
                            transport=transport,
                            departure_time=departure_datetime,
                            defaults={'arrival_time': arrival_datetime}
                        )

                        if created:
                            # Create seats for this schedule
                            self.create_seats_for_schedule(schedule)
                            schedules_data.append(schedule)

        self.stdout.write(f'Created {len(schedules_data)} schedules with seats')
        self.stdout.write(self.style.SUCCESS('Mock data creation completed!'))

    def create_seats_for_schedule(self, schedule):
        """Create seats for a schedule"""
        seat_layouts = {
            'BUS': [
                ['A1', 'A2', 'A3', 'A4'],
                ['B1', 'B2', 'B3', 'B4'],
                ['C1', 'C2', 'C3', 'C4'],
                ['D1', 'D2', 'D3', 'D4'],
                ['E1', 'E2', 'E3', 'E4'],
            ],
            'TRAIN': [
                ['A1', 'A2', 'A3', 'A4', 'A5'],
                ['B1', 'B2', 'B3', 'B4', 'B5'],
                ['C1', 'C2', 'C3', 'C4', 'C5'],
                ['D1', 'D2', 'D3', 'D4', 'D5'],
                ['E1', 'E2', 'E3', 'E4', 'E5'],
                ['F1', 'F2', 'F3', 'F4', 'F5'],
            ],
            'FLIGHT': [
                ['A1', 'A2', 'A3', 'A4', 'A5', 'A6'],
                ['B1', 'B2', 'B3', 'B4', 'B5', 'B6'],
                ['C1', 'C2', 'C3', 'C4', 'C5', 'C6'],
                ['D1', 'D2', 'D3', 'D4', 'D5', 'D6'],
                ['E1', 'E2', 'E3', 'E4', 'E5', 'E6'],
                ['F1', 'F2', 'F3', 'F4', 'F5', 'F6'],
            ]
        }

        layout = seat_layouts.get(schedule.transport.transport_type.name, seat_layouts['BUS'])

        for row_idx, row in enumerate(layout):
            for seat_number in row:
                Seat.objects.get_or_create(
                    route_schedule=schedule,
                    seat_number=seat_number,
                    defaults={'status': 'AVAILABLE'}
                )