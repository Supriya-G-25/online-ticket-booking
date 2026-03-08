# Developer Reference Guide

## Application Flow

### User Journey

```
1. REGISTRATION
   ├─ /auth/register/
   ├─ User fills form
   ├─ Validation check
   └─ User profile auto-created

2. LOGIN
   ├─ /auth/login/
   ├─ Authenticate user
   └─ Redirect to home

3. SEARCH
   ├─ / (home page)
   ├─ Fill search form
   ├─ /search/ (results page)
   └─ Display available transports

4. BOOKING
   ├─ /booking/select-seats/<schedule_id>/
   ├─ Interactive seat selection
   ├─ /booking/details/<schedule_id>/
   ├─ Enter passenger details
   └─ /booking/confirmation/<booking_id>/

5. BOOKING MANAGEMENT
   ├─ /booking/history/
   ├─ View all bookings
   ├─ /booking/detail/<booking_id>/
   ├─ View booking details
   └─ Cancel booking
```

## Key Models & Relationships

```
User (Django builtin)
  └─ UserProfile (One-to-One)
  └─ Booking (One-to-Many)
  └─ WaitingList (One-to-Many)

Transport
  ├─ TransportType (FK)
  └─ RouteSchedule (One-to-Many)

Route (source_city, destination_city)
  └─ RouteSchedule (One-to-Many)

RouteSchedule
  ├─ Transport (FK)
  ├─ Route (FK)
  ├─ Seat (One-to-Many)
  ├─ Booking (One-to-Many)
  └─ WaitingList (One-to-Many)

Seat
  ├─ RouteSchedule (FK)
  └─ Booking (One-to-One nullable)

Booking
  ├─ User (FK)
  ├─ RouteSchedule (FK)
  ├─ Seat (FK nullable for waiting list)
  └─ Ticket (One-to-One)

WaitingList
  ├─ User (FK)
  ├─ RouteSchedule (FK)
  └─ Booking (FK nullable - filled when confirmed)

Ticket
  └─ Booking (One-to-One)
```

## Important Functions

### Seat Management (booking/utils.py)

```python
create_seats_for_schedule(route_schedule, rows=10, cols=6)
# Creates seat records in database for a schedule

get_seat_layout_with_status(route_schedule)
# Returns 2D array of seat objects with current status

auto_allocate_seat(route_schedule)
# Finds and returns first available seat

book_seat(seat, user, passenger_details, price)
# Creates booking and marks seat as booked

cancel_booking(booking)
# Marks booking as cancelled and releases seat
```

### Waiting List Management (booking/utils.py)

```python
add_to_waiting_list(user, route_schedule, passenger_details)
# Adds user to waiting list with position

process_waiting_list(route_schedule)
# Confirms first waiting user when seat available
# Updates positions of remaining users
```

## Important Views

### Authentication Views (users/views.py)

```
register(request)         # POST: Create new user
login_view(request)       # POST: Authenticate user
logout_view(request)      # GET: Logout user
profile(request)          # GET/POST: View/edit profile
```

### Search Views (transport/views.py)

```
home(request)            # GET: Display home page
search_transport(request) # GET: Search results
```

### Booking Views (booking/views.py)

```
select_seats(request, schedule_id)           # Seat selection page
book_seat_ajax(request, schedule_id)         # AJAX: Store selected seat
booking_details(request, schedule_id)        # Enter passenger info
booking_confirmation(request, booking_id)    # Show confirmation
booking_history(request)                     # Show all bookings
booking_detail(request, booking_id)          # Show booking details
cancel_booking_view(request, booking_id)     # Cancel booking
waiting_list_view(request, schedule_id)      # Join waiting list
my_waiting_list(request)                     # View waiting list
```

## Important Admin Classes

```
UserProfileAdmin          # Filter by is_admin, city, date
TransportAdmin            # Filter by type and status
RouteAdmin               # Search and filter by city
RouteScheduleAdmin       # Date hierarchy for schedules
SeatAdmin                # Filter by status
BookingAdmin             # Date hierarchy, search by ticket
WaitingListAdmin         # Sort by position
TicketAdmin              # List bookings
ReviewAdmin              # Date hierarchy for reviews
```

## Database Queries Examples

### Get transport stats
```python
Transport.objects.filter(is_active=True).count()
RouteSchedule.objects.filter(is_active=True).count()
Booking.objects.filter(status='BOOKED').count()
```

### Get available seats
```python
Seat.objects.filter(route_schedule=schedule, status='AVAILABLE')
```

### Get user bookings
```python
user.bookings.filter(status='BOOKED').order_by('-booking_date')
```

### Get waiting list
```python
WaitingList.objects.filter(route_schedule=schedule, status='WAITING').order_by('position')
```

## URL Patterns

### Public Routes
```
GET  /                                  # Home
GET  /search/                           # Search
GET  /auth/register/                    # Register form
POST /auth/register/                    # Create user
GET  /auth/login/                       # Login form
POST /auth/login/                       # Authenticate
```

### Protected Routes (Login required)
```
GET  /auth/profile/
POST /auth/profile/
GET  /auth/logout/
GET  /booking/history/
GET  /booking/detail/<id>/
POST /booking/cancel/<id>/
GET  /booking/select-seats/<schedule_id>/
POST /booking/book-seat/<schedule_id>/
GET  /booking/details/<schedule_id>/
GET  /booking/confirmation/<id>/
GET  /booking/waiting-list/<schedule_id>/
GET  /booking/my-waiting-list/
```

### Admin Routes (is_admin required)
```
GET  /admin/dashboard/
GET  /admin/schedules/
GET  /admin/transports/
```

## Form Submissions

### Registration Form
```
Fields: username, email, password, confirm_password, first_name, last_name
Validations: 
  - Password length >= 6
  - Passwords match
  - Username/email unique
```

### Booking Details Form
```
Fields: passenger_name, passenger_age, passenger_email, passenger_phone
Validations: All required
```

### Waiting List Form
```
Fields: passenger_name, passenger_age, passenger_email, passenger_phone
Validations: All required
```

## Template Inheritance

```
base.html (with purple theme)
├── transport/home.html
├── transport/search_results.html
├── transport/admin_dashboard.html
├── transport/manage_schedules.html
├── transport/manage_transports.html
├── users/login.html
├── users/register.html
├── users/profile.html
├── booking/select_seats.html
├── booking/booking_details.html
├── booking/booking_confirmation.html
├── booking/booking_history.html
├── booking/booking_detail.html
├── booking/waiting_list.html
└── booking/my_waiting_list.html
```

## Static Assets

### CSS (inline in base.html)
```
- Purple gradient backgrounds
- Bootstrap 5 utilities
- Custom cards and buttons
- Responsive grid system
```

### JavaScript
```
- Seat selection with AJAX
- Form validation
- Interactive UI
```

## AJAX Endpoints

### POST /booking/book-seat/<schedule_id>/
```
Request:
  - seat_id (optional, null for auto-allocation)

Response:
  - {success: true}  or
  - {success: false, error: "message"}

Session Storage:
  - booking_seat_id
  - booking_schedule_id
```

## Configuration Settings

### key settings.py variables
```python
DEBUG = True                    # development
SECRET_KEY = '...'             # change in production
ALLOWED_HOSTS = ['*']          # change in production
DATABASES = {...sqlite3...}    # change to PostgreSQL
LOGIN_URL = 'users:login'
LOGIN_REDIRECT_URL = 'transport:home'
LOGOUT_REDIRECT_URL = 'transport:home'
EMAIL_BACKEND = '...console...' # change for production
```

## Error Handling

### Common Validations
```python
# Check seat availability
if seat.status != 'AVAILABLE':
    raise error

# Check booking permission
if booking.user != request.user:
    raise PermissionDenied

# Check cancellation allowed
if booking.route_schedule.departure_time < timezone.now():
    raise error
```

## Performance Optimization

### select_related (Reduce queries)
```python
Booking.objects.select_related(
    'user', 'route_schedule',
    'route_schedule__transport',
    'route_schedule__route'
)
```

### Database Indexes
```python
# Automatically created indexes
- Booking: (user, status), (ticket_id), (route_schedule)
- WaitingList: (route_schedule, status)
```

## Testing Scenarios

1. **User Registration & Login**
   - Register new user
   - Login with credentials
   - Access protected views

2. **Search & Filter**
   - Search by source-destination
   - Filter by date
   - Filter by transport type

3. **Seat Selection**
   - Click available seat (turns highlighted)
   - Auto-allocate seat
   - Proceed to next step

4. **Booking**
   - Enter passenger details
   - Confirm booking
   - Get ticket ID

5. **Waiting List**
   - Book fully-booked route
   - Join waiting list
   - Cancel another booking
   - Check if auto-confirmed

6. **Cancellation**
   - Cancel booking
   - Verify seat released
   - Check if waiting list processed

## Debugging Tips

### Check User Status
```python
user.is_authenticated
user.profile.is_admin
user.bookings.count()
```

### Check Seat Status
```python
schedule.available_seats_count()
Seat.objects.filter(route_schedule=schedule, status='AVAILABLE').count()
```

### Check Waiting List
```python
WaitingList.objects.filter(route_schedule=schedule).order_by('position')
```

### View Logs
```bash
python manage.py shell
>>> from booking.models import *
>>> Booking.objects.all()
>>> WaitingList.objects.all()
```

## Common Issues & Solutions

**Issue**: Seat not appearing
```
Solution: Create seats via utils.create_seats_for_schedule()
```

**Issue**: Waiting list not processing
```
Solution: Call process_waiting_list() after cancellation
```

**Issue**: User not admin
```
Solution: Set is_admin=True on UserProfile in admin
```

---

This guide covers the essential structure and flow of the application.
Refer to inline code comments for more detailed information.
