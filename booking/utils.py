"""Utility functions for seat allocation and booking logic"""
from booking.models import Booking, WaitingList
from transport.models import Seat, RouteSchedule
from django.utils import timezone
from datetime import datetime


def generate_seat_layout(route_schedule, rows=10, cols=6):
    """
    Generate seat layout for a transport.
    Creates alphanumeric seat numbers like A1, A2, B1, B2, etc.
    """
    seat_layout = []
    row_labels = [chr(65 + i) for i in range(rows)]  # A, B, C, D, ...
    
    for row_label in row_labels:
        row_seats = []
        for col in range(1, cols + 1):
            seat_number = f"{row_label}{col}"
            row_seats.append({
                'number': seat_number,
                'status': 'AVAILABLE'
            })
        seat_layout.append(row_seats)
    
    return seat_layout


def create_seats_for_schedule(route_schedule, rows=10, cols=6):
    """
    Create seats for a route schedule in the database.
    """
    row_labels = [chr(65 + i) for i in range(rows)]
    seats = []
    
    for row_label in row_labels:
        for col in range(1, cols + 1):
            seat_number = f"{row_label}{col}"
            seats.append(Seat(
                route_schedule=route_schedule,
                seat_number=seat_number,
                status='AVAILABLE'
            ))
    
    Seat.objects.bulk_create(seats, ignore_conflicts=True)
    return seats


def get_seat_layout_with_status(route_schedule, rows=10, cols=6):
    """
    Get current seat layout with actual booking status from database.
    """
    seat_layout = []
    row_labels = [chr(65 + i) for i in range(rows)]
    
    for row_label in row_labels:
        row_seats = []
        for col in range(1, cols + 1):
            seat_number = f"{row_label}{col}"
            try:
                seat = Seat.objects.get(
                    route_schedule=route_schedule,
                    seat_number=seat_number
                )
                row_seats.append({
                    'number': seat_number,
                    'status': seat.status,
                    'id': seat.id
                })
            except Seat.DoesNotExist:
                row_seats.append({
                    'number': seat_number,
                    'status': 'AVAILABLE',
                    'id': None
                })
        seat_layout.append(row_seats)
    
    return seat_layout


def auto_allocate_seat(route_schedule):
    """
    Automatically allocate first available seat.
    Returns seat object if available, None if no seats available.
    """
    available_seat = Seat.objects.filter(
        route_schedule=route_schedule,
        status='AVAILABLE'
    ).first()
    
    return available_seat


def book_seat(seat, user, passenger_details, price):
    """
    Book a seat and create booking.
    Returns booking object on success.
    """
    ticket_id = None
    booking = Booking.objects.create(
        user=user,
        route_schedule=seat.route_schedule,
        seat=seat,
        passenger_name=passenger_details['name'],
        passenger_phone=passenger_details['phone'],
        passenger_email=passenger_details['email'],
        passenger_age=passenger_details['age'],
        price=price,
        status='BOOKED',
        paid=False
    )
    
    seat.status = 'BOOKED'
    seat.save()
    
    return booking


def add_to_waiting_list(user, route_schedule, passenger_details):
    """
    Add user to waiting list if no seats available.
    Returns waiting_list entry.
    """
    # Get the next position in waiting list
    last_position = WaitingList.objects.filter(
        route_schedule=route_schedule,
        status='WAITING'
    ).count()
    
    position = last_position + 1
    
    waiting_list = WaitingList.objects.create(
        user=user,
        route_schedule=route_schedule,
        passenger_name=passenger_details['name'],
        passenger_phone=passenger_details['phone'],
        passenger_email=passenger_details['email'],
        passenger_age=passenger_details['age'],
        position=position,
        status='WAITING'
    )
    
    return waiting_list


def process_waiting_list(route_schedule):
    """
    Process waiting list when a seat becomes available.
    Confirm the first waiting user automatically.
    """
    waiting_user = WaitingList.objects.filter(
        route_schedule=route_schedule,
        status='WAITING'
    ).order_by('position').first()
    
    if waiting_user:
        available_seat = Seat.objects.filter(
            route_schedule=route_schedule,
            status='AVAILABLE'
        ).first()
        
        if available_seat:
            # Create booking for waiting user
            booking = Booking.objects.create(
                user=waiting_user.user,
                route_schedule=route_schedule,
                seat=available_seat,
                passenger_name=waiting_user.passenger_name,
                passenger_phone=waiting_user.passenger_phone,
                passenger_email=waiting_user.passenger_email,
                passenger_age=waiting_user.passenger_age,
                status='BOOKED',
                price=route_schedule.transport.base_price,
                paid=False
            )
            
            available_seat.status = 'BOOKED'
            available_seat.save()
            
            # Update waiting list
            waiting_user.status = 'CONFIRMED'
            waiting_user.confirmed_at = timezone.now()
            waiting_user.confirmed_booking = booking
            waiting_user.save()
            
            # Update positions for remaining users
            remaining_waitlist = WaitingList.objects.filter(
                route_schedule=route_schedule,
                status='WAITING'
            ).order_by('position')
            
            for idx, wl in enumerate(remaining_waitlist, 1):
                wl.position = idx
                wl.save()
            
            return booking
    
    return None


def cancel_booking(booking):
    """
    Cancel a booking and make seat available.
    Process waiting list if seat becomes available.
    """
    if booking.status == 'CANCELLED':
        return False
    
    # Make seat available again
    if booking.seat:
        booking.seat.status = 'AVAILABLE'
        booking.seat.save()
    
    # Update booking
    booking.status = 'CANCELLED'
    booking.cancelled_at = timezone.now()
    booking.save()
    
    # Process waiting list
    if booking.seat:
        process_waiting_list(booking.route_schedule)
    
    return True


def get_available_seats_count(route_schedule):
    """Get count of available seats for a schedule"""
    return Seat.objects.filter(
        route_schedule=route_schedule,
        status='AVAILABLE'
    ).count()


def get_booking_statistics(route_schedule):
    """Get booking statistics for a route schedule"""
    total_seats = route_schedule.transport.total_seats
    booked = Booking.objects.filter(
        route_schedule=route_schedule,
        status='BOOKED'
    ).count()
    cancelled = Booking.objects.filter(
        route_schedule=route_schedule,
        status='CANCELLED'
    ).count()
    waiting = WaitingList.objects.filter(
        route_schedule=route_schedule,
        status='WAITING'
    ).count()
    
    return {
        'total': total_seats,
        'booked': booked,
        'available': total_seats - booked,
        'cancelled': cancelled,
        'waiting': waiting,
        'percentage': (booked / total_seats * 100) if total_seats > 0 else 0
    }
