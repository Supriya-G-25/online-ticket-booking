from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from .models import Booking, WaitingList, Seat
from .utils import (
    get_seat_layout_with_status, create_seats_for_schedule,
    book_seat, add_to_waiting_list, cancel_booking, get_available_seats_count,
    process_waiting_list
)
from transport.models import RouteSchedule
from django.utils import timezone


@login_required(login_url='users:login')
def select_seats(request, schedule_id):
    """Seat selection view"""
    schedule = get_object_or_404(RouteSchedule, id=schedule_id)
    
    # Ensure seats exist for this schedule
    if not Seat.objects.filter(route_schedule=schedule).exists():
        create_seats_for_schedule(schedule)
    
    available_count = get_available_seats_count(schedule)
    seat_layout = get_seat_layout_with_status(schedule)
    
    context = {
        'schedule': schedule,
        'seat_layout': seat_layout,
        'available_count': available_count,
        'total_seats': schedule.transport.total_seats,
        'base_price': schedule.transport.base_price,
    }
    
    return render(request, 'booking/select_seats.html', context)


@login_required(login_url='users:login')
@require_http_methods(["POST"])
def book_seat_ajax(request, schedule_id):
    """AJAX endpoint for seat booking"""
    schedule = get_object_or_404(RouteSchedule, id=schedule_id)
    seat_id = request.POST.get('seat_id', '').strip()
    
    # if seat_id is empty string or not provided, attempt auto-allocation
    if seat_id:
        try:
            seat = Seat.objects.get(id=seat_id)
        except Seat.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Invalid seat ID'})
        if seat.status != 'AVAILABLE':
            return JsonResponse({'success': False, 'error': 'Seat not available'})
    else:
        # try to auto allocate first available seat
        from .utils import auto_allocate_seat
        seat = auto_allocate_seat(schedule)
        if not seat:
            return JsonResponse({'success': False, 'error': 'No seats available for auto-allocation'})
        seat_id = str(seat.id)  # store actual id for session
    
    # Store in session for next step
    request.session['booking_seat_id'] = seat_id
    request.session['booking_schedule_id'] = schedule_id
    
    return JsonResponse({'success': True})


@login_required(login_url='users:login')
def booking_details(request, schedule_id):
    """Passenger details and billing information"""
    schedule = get_object_or_404(RouteSchedule, id=schedule_id)
    seat_id = request.session.get('booking_seat_id')
    
    if not seat_id:
        messages.error(request, 'Please select a seat first')
        return redirect('booking:select_seats', schedule_id=schedule_id)
    
    seat = get_object_or_404(Seat, id=seat_id)
    
    if request.method == 'POST':
        passenger_name = request.POST.get('passenger_name')
        passenger_phone = request.POST.get('passenger_phone')
        passenger_email = request.POST.get('passenger_email')
        passenger_age = request.POST.get('passenger_age')
        
        # Billing information
        full_name = request.POST.get('full_name')
        address_line1 = request.POST.get('address_line1')
        address_line2 = request.POST.get('address_line2', '')
        city = request.POST.get('city')
        state = request.POST.get('state')
        postal_code = request.POST.get('postal_code')
        country = request.POST.get('country', 'India')
        
        if not all([passenger_name, passenger_phone, passenger_email, passenger_age, 
                   full_name, address_line1, city, state, postal_code]):
            messages.error(request, 'All required fields must be filled')
            return render(request, 'booking/booking_details.html', {
                'schedule': schedule,
                'seat': seat,
                'user': request.user,
            })
        
        # Create booking (unpaid)
        passenger_details = {
            'name': passenger_name,
            'phone': passenger_phone,
            'email': passenger_email,
            'age': int(passenger_age)
        }
        
        booking = book_seat(seat, request.user, passenger_details, schedule.transport.base_price)
        
        # Create billing address
        from .models import BillingAddress
        BillingAddress.objects.create(
            booking=booking,
            full_name=full_name,
            address_line1=address_line1,
            address_line2=address_line2,
            city=city,
            state=state,
            postal_code=postal_code,
            country=country
        )
        
        # Store booking id in session for payment
        request.session['booking_id'] = booking.id
        
        # Clear seat session
        del request.session['booking_seat_id']
        del request.session['booking_schedule_id']
        
        return redirect('booking:payment', booking_id=booking.id)
    
    context = {
        'schedule': schedule,
        'seat': seat,
        'user': request.user,
    }
    
    return render(request, 'booking/booking_details.html', context)


@login_required(login_url='users:login')
def booking_confirmation(request, booking_id):
    """Booking confirmation page"""
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    
    context = {
        'booking': booking,
    }
    
    return render(request, 'booking/booking_confirmation.html', context)


@login_required(login_url='users:login')
def payment(request, booking_id):
    """Payment processing page"""
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    
    if booking.paid:
        messages.info(request, 'Payment already completed')
        return redirect('booking:booking_confirmation', booking_id=booking.id)
    
    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')
        
        if not payment_method:
            messages.error(request, 'Please select a payment method')
            return render(request, 'booking/payment.html', {'booking': booking})
        
        # Simulate payment processing
        import uuid
        transaction_id = f"TXN-{uuid.uuid4().hex[:12].upper()}"
        
        # Create payment record
        from .models import Payment
        payment_obj = Payment.objects.create(
            booking=booking,
            amount=booking.price,
            payment_method=payment_method,
            status='COMPLETED',  # Simulate success
            transaction_id=transaction_id,
            payment_gateway_response={'status': 'success', 'simulated': True}
        )
        
        # Update booking
        booking.paid = True
        booking.payment_id = transaction_id
        booking.save()
        
        messages.success(request, f'Payment successful! Transaction ID: {transaction_id}')
        
        return redirect('booking:booking_confirmation', booking_id=booking.id)
    
    context = {
        'booking': booking,
    }
    
    return render(request, 'booking/payment.html', context)


@login_required(login_url='users:login')
def booking_history(request):
    """User booking history"""
    status_filter = request.GET.get('status', '')
    
    bookings_query = Booking.objects.filter(user=request.user).select_related(
        'route_schedule', 'route_schedule__transport', 'route_schedule__route'
    ).order_by('-booking_date')
    
    if status_filter:
        bookings_query = bookings_query.filter(status=status_filter)
    
    context = {
        'bookings': bookings_query,
        'status_filter': status_filter,
        'status_choices': Booking._meta.get_field('status').choices,
        'now': timezone.now(),
    }
    
    return render(request, 'booking/booking_history.html', context)


@login_required(login_url='users:login')
def booking_detail(request, booking_id):
    """View booking details"""
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    
    context = {
        'booking': booking,
        'now': timezone.now(),
    }
    
    return render(request, 'booking/booking_detail.html', context)


@login_required(login_url='users:login')
@require_http_methods(["POST"])
def cancel_booking_view(request, booking_id):
    """Cancel a booking"""
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    
    if booking.status == 'CANCELLED':
        messages.warning(request, 'This booking is already cancelled')
    elif booking.route_schedule.departure_time < timezone.now():
        messages.error(request, 'Cannot cancel bookings for past dates')
    else:
        cancel_booking(booking)
        messages.success(request, 'Booking cancelled successfully')
    
    return redirect('booking:booking_history')


@login_required(login_url='users:login')
def waiting_list_view(request, schedule_id):
    """Add to waiting list"""
    schedule = get_object_or_404(RouteSchedule, id=schedule_id)
    
    # Check if seats are available
    if schedule.available_seats_count() > 0:
        messages.warning(request, 'Seats are still available. Please book directly.')
        return redirect('booking:select_seats', schedule_id=schedule_id)
    
    if request.method == 'POST':
        passenger_name = request.POST.get('passenger_name')
        passenger_phone = request.POST.get('passenger_phone')
        passenger_email = request.POST.get('passenger_email')
        passenger_age = request.POST.get('passenger_age')
        
        if not all([passenger_name, passenger_phone, passenger_email, passenger_age]):
            messages.error(request, 'All fields are required')
            return render(request, 'booking/waiting_list.html', {'schedule': schedule})
        
        # Check if already in waiting list
        existing = WaitingList.objects.filter(
            user=request.user,
            route_schedule=schedule,
            status='WAITING'
        ).exists()
        
        if existing:
            messages.warning(request, 'You are already in the waiting list')
            return redirect('booking:waiting_list', schedule_id=schedule_id)
        
        passenger_details = {
            'name': passenger_name,
            'phone': passenger_phone,
            'email': passenger_email,
            'age': int(passenger_age)
        }
        
        wl = add_to_waiting_list(request.user, schedule, passenger_details)
        messages.success(request, f'Added to waiting list at position {wl.position}')
        return redirect('booking:booking_history')
    
    context = {
        'schedule': schedule,
    }
    
    return render(request, 'booking/waiting_list.html', context)


@login_required(login_url='users:login')
def my_waiting_list(request):
    """View user's waiting list entries"""
    waiting_list = WaitingList.objects.filter(user=request.user).select_related(
        'route_schedule', 'route_schedule__transport', 'route_schedule__route'
    ).order_by('position')
    
    context = {
        'waiting_list': waiting_list,
    }
    
    return render(request, 'booking/my_waiting_list.html', context)
