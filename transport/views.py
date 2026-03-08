from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Q
from django.utils import timezone
from datetime import timedelta
from .models import Transport, Route, RouteSchedule, Seat
from booking.models import Booking


def home(request):
    """Home page view"""
    # Get unique cities for dropdown
    routes = Route.objects.all()
    source_cities = sorted(set(routes.values_list('source_city', flat=True)))
    destination_cities = sorted(set(routes.values_list('destination_city', flat=True)))
    
    transport_types = [('BUS', 'Bus'), ('TRAIN', 'Train'), ('FLIGHT', 'Flight')]
    
    context = {
        'source_cities': source_cities,
        'destination_cities': destination_cities,
        'transport_types': transport_types,
    }
    
    return render(request, 'transport/home.html', context)


def search_transport(request):
    """Search transport based on criteria"""
    source = request.GET.get('source', '').strip()
    destination = request.GET.get('destination', '').strip()
    travel_date = request.GET.get('date', '')
    transport_type = request.GET.get('transport_type', '')
    
    if not all([source, destination, travel_date]):
        return render(request, 'transport/search_results.html', {
            'error': 'Please fill all fields'
        })
    
    try:
        from datetime import datetime
        travel_datetime = datetime.strptime(travel_date, '%Y-%m-%d')
    except ValueError:
        return render(request, 'transport/search_results.html', {
            'error': 'Invalid date format'
        })
    
    # Search for routes
    routes_query = Route.objects.filter(
        source_city__iexact=source,
        destination_city__iexact=destination
    )
    
    if not routes_query.exists():
        return render(request, 'transport/search_results.html', {
            'error': f'No routes found from {source} to {destination}'
        })
    
    # Search for schedules
    start_datetime = travel_datetime
    end_datetime = travel_datetime + timedelta(days=1)
    
    schedules_query = RouteSchedule.objects.filter(
        route__in=routes_query,
        departure_time__gte=start_datetime,
        departure_time__lt=end_datetime,
        is_active=True
    ).select_related('transport', 'route')
    
    if transport_type:
        schedules_query = schedules_query.filter(
            transport__transport_type__name=transport_type
        )
    
    schedules = schedules_query.order_by('departure_time')
    
    # Add available seats count
    for schedule in schedules:
        schedule.available_seats = schedule.available_seats_count()
    
    context = {
        'schedules': schedules,
        'search_params': {
            'source': source,
            'destination': destination,
            'date': travel_date,
            'transport_type': transport_type
        }
    }
    
    return render(request, 'transport/search_results.html', context)


def schedule_detail(request, schedule_id):
    """View schedule details"""
    schedule = get_object_or_404(RouteSchedule, id=schedule_id)
    
    context = {
        'schedule': schedule,
        'available_seats': schedule.available_seats_count(),
        'total_seats': schedule.transport.total_seats,
    }
    
    return render(request, 'transport/schedule_detail.html', context)


@login_required(login_url='users:login')
def admin_dashboard(request):
    """Admin dashboard view"""
    if not request.user.profile.is_admin and not request.user.is_staff:
        return render(request, 'error.html', {
            'error': 'Access Denied! Only admins can access this page.'
        }, status=403)
    
    # Get statistics
    total_transports = Transport.objects.filter(is_active=True).count()
    total_schedules = RouteSchedule.objects.filter(is_active=True).count()
    total_bookings = Booking.objects.filter(status='BOOKED').count()
    total_revenue = sum(b.price for b in Booking.objects.filter(status='BOOKED', paid=True))
    
    # Get recent bookings
    recent_bookings = Booking.objects.select_related(
        'user', 'route_schedule'
    ).order_by('-booking_date')[:10]
    
    # Get transport statistics
    transports = Transport.objects.filter(is_active=True)
    
    context = {
        'total_transports': total_transports,
        'total_schedules': total_schedules,
        'total_bookings': total_bookings,
        'total_revenue': total_revenue,
        'recent_bookings': recent_bookings,
        'transports': transports,
    }
    
    return render(request, 'transport/admin_dashboard.html', context)


@login_required(login_url='users:login')
def manage_schedules(request):
    """Manage transport schedules"""
    if not request.user.profile.is_admin and not request.user.is_staff:
        return render(request, 'error.html', {
            'error': 'Access Denied!'
        }, status=403)
    
    schedules = RouteSchedule.objects.select_related(
        'transport', 'route'
    ).order_by('-departure_time')
    
    context = {
        'schedules': schedules,
    }
    
    return render(request, 'transport/manage_schedules.html', context)


@login_required(login_url='users:login')
def manage_transports(request):
    """Manage transports"""
    if not request.user.profile.is_admin and not request.user.is_staff:
        return render(request, 'error.html', {
            'error': 'Access Denied!'
        }, status=403)
    
    transports = Transport.objects.select_related('transport_type').order_by('-created_at')
    
    context = {
        'transports': transports,
    }
    
    return render(request, 'transport/manage_transports.html', context)
