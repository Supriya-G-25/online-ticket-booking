# Online Ticket Booking System

A full-stack Django application for booking tickets for buses, trains, and flights with seat selection, waiting list management, and admin dashboard.

## Features

### User Features
- **User Authentication**: Registration, login, logout, and password hashing
- **User Profile**: Update personal information, contact details, and address
- **Transport Search**: Filter by source city, destination city, travel date, and transport type
- **Seat Selection**: Interactive seat layout with color-coded availability
- **Auto Seat Allocation**: Let the system choose the best available seat
- **Seat Management**: Grid-based seat layout (Green = Available, Red = Booked, Gray = Blocked)
- **Waiting List**: Join waiting list when all seats are booked
- **Booking History**: View all bookings with filtering by status
- **Ticket Cancellation**: Cancel bookings with automatic seat release
- **Waiting List Processing**: Automatic seat confirmation from waiting list

### Admin Features
- **Admin Dashboard**: View statistics and recent bookings
- **Transport Management**: Add, edit, delete buses, trains, and flights
- **Schedule Management**: Create and manage transport schedules
- **Route Management**: Define routes with source, destination, and distance
- **Seat Availability**: Real-time seat availability tracking
- **Booking Statistics**: View booking data and revenue

## Technology Stack

- **Backend**: Django 3.2
- **Frontend**: HTML5, CSS3, Bootstrap 5, JavaScript
- **Database**: SQLite (default) / PostgreSQL
- **Server**: Django Development Server
- **Additional Libraries**:
  - Pillow: Image handling
  - reportlab: PDF generation
  - qrcode: QR code generation

## Project Structure

```
ticket_booking_system/
├── manage.py
├── requirements.txt
├── README.md
├── db.sqlite3
├── ticket_system/                 # Project configuration
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── users/                         # User management app
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── signals.py
│   ├── urls.py
│   └── views.py
├── transport/                     # Transport management app
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── booking/                       # Booking management app
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── urls.py
│   ├── utils.py
│   └── views.py
├── templates/
│   ├── base.html
│   ├── transport/
│   │   ├── home.html
│   │   ├── search_results.html
│   │   ├── admin_dashboard.html
│   │   ├── manage_schedules.html
│   │   └── manage_transports.html
│   ├── users/
│   │   ├── login.html
│   │   ├── register.html
│   │   └── profile.html
│   └── booking/
│       ├── select_seats.html
│       ├── booking_details.html
│       ├── booking_confirmation.html
│       ├── booking_history.html
│       ├── booking_detail.html
│       ├── waiting_list.html
│       └── my_waiting_list.html
├── static/
│   ├── css/
│   └── js/
└── media/
```

## Database Models

### Users App
- **UserProfile**: Extended user profile with contact and address information

### Transport App
- **TransportType**: Bus, Train, Flight types
- **Transport**: Transport information (name, operator, seats, price)
- **Route**: Source and destination cities with distance
- **RouteSchedule**: Schedule for a transport on a specific route
- **Seat**: Individual seats in a transport with availability status

### Booking App
- **Booking**: Ticket booking information
- **WaitingList**: Users waiting for seats
- **Ticket**: Ticket details with QR code and PDF
- **Review**: User reviews and ratings

## Installation & Setup

### Prerequisites
- Python 3.8+
- pip (Python package manager)
- Virtual environment (recommended)

### Step 1: Clone or Extract the Project
```bash
cd "ticket booking system"
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure Database
The project uses SQLite by default. To use PostgreSQL:
1. Update `DATABASES` in `ticket_system/settings.py`
2. Install PostgreSQL and create a database

### Step 5: Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 6: Create Superuser (Admin)
```bash
python manage.py createsuperuser
```

### Step 7: Collect Static Files
```bash
python manage.py collectstatic --noinput
```

### Step 8: Load Sample Data (Optional)
You can create sample data through Django admin or by running a script.

### Step 9: Run Development Server
```bash
python manage.py runserver
```

The application will be available at: `http://127.0.0.1:8000/`

## Usage

### For Users
1. **Register** at `/auth/register/`
2. **Login** at `/auth/login/`
3. **Search** for transports on the home page
4. **Select seats** from the interactive seat layout
5. **Confirm booking** with passenger details
6. **View bookings** at `/booking/history/`
7. **Cancel bookings** if needed
8. **Join waiting list** for fully booked routes

### For Admins
1. **Login** with admin credentials
2. **Access admin dashboard** at `/admin/dashboard/`
3. **Manage transports** at `/admin/transports/`
4. **Manage schedules** at `/admin/schedules/`
5. **Add/edit via Django Admin** at `/admin/`

## Color Scheme

The application uses a **Pastel Purple** theme:
- Primary Purple: #B89FD9
- Light Purple: #D5C6E0
- Lavender: #C8B6DB
- Blush Pink: #F5D5E3
- Mint Green: #D4E8E1
- Light Yellow: #F5F0D9

## API Endpoints

### User Routes
- `/auth/register/` - User registration
- `/auth/login/` - User login
- `/auth/logout/` - User logout
- `/auth/profile/` - User profile

### Transport Routes
- `/` - Home page
- `/search/` - Search transports
- `/schedule/<id>/` - Schedule details
- `/admin/dashboard/` - Admin dashboard
- `/admin/schedules/` - Manage schedules
- `/admin/transports/` - Manage transports

### Booking Routes
- `/booking/select-seats/<schedule_id>/` - Select seats
- `/booking/details/<schedule_id>/` - Booking details
- `/booking/confirmation/<booking_id>/` - Confirmation
- `/booking/history/` - Booking history
- `/booking/detail/<booking_id>/` - Booking details
- `/booking/cancel/<booking_id>/` - Cancel booking
- `/booking/waiting-list/<schedule_id>/` - Join waiting list
- `/booking/my-waiting-list/` - My waiting list

## Key Features Explained

### Seat Allocation Logic
- **Auto-allocation**: Finds the first available seat automatically
- **Manual selection**: Users can select specific seats from the layout
- **Waiting list**: When fully booked, users are placed in a priority queue

### Waiting List Processing
1. User joins waiting list when all seats are booked
2. When a seat becomes available (booking canceled):
   - First user in waiting list is notified
   - Seat is automatically assigned
   - User's booking status changes from "WAITING" to "BOOKED"
3. Remaining users' positions are updated

### Seat Status
- **AVAILABLE** (Green): Can be booked
- **BOOKED** (Red): Already reserved
- **BLOCKED** (Gray): Not available for booking

## Security Features

- Password hashing using Django's built-in system
- CSRF protection on all forms
- SQL injection prevention through ORM
- User authentication required for bookings
- Admin-only access to management features

## Future Enhancements

- PDF ticket generation with booking details
- QR code generation for ticket verification
- Email notifications for bookings and cancellations
- Payment gateway integration
- Mobile app version
- Rating and review system
- Multi-language support
- Real-time seat availability updates
- Automated canceled booking processing

## Troubleshooting

### Database Issues
```bash
# Reset database (WARNING: Deletes all data)
rm db.sqlite3
python manage.py migrate
```

### Static Files Not Loading
```bash
python manage.py collectstatic --clear --noinput
```

### Port Already in Use
```bash
python manage.py runserver 8001  # Use different port
```

## Support

For issues and feature requests, please contact the development team.

## License

This project is licensed under the MIT License.

## Author

Created as a comprehensive Django learning project.

---

**Happy Booking!** 🎫
