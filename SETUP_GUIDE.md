# Quick Start Guide - Ticket Booking System

## Step-by-Step Setup Instructions

### 1. Install Python Dependencies
```bash
cd "c:\Users\SUPRIYA\OneDrive\Desktop\ticket booking system"
pip install -r requirements.txt
```

### 2. Apply Database Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. Create Admin User
```bash
python manage.py createsuperuser
```
Follow the prompts to create your admin account.

### 4. Create Sample Data (Optional)
You can create sample transports, routes, and schedules via Django admin at:
`http://localhost:8000/admin/`

### 5. Start Development Server
```bash
python manage.py runserver
```

The application will be running at: **http://127.0.0.1:8000/**

## Admin Panel Access

1. Navigate to: `http://127.0.0.1:8000/admin/`
2. Login with your superuser credentials
3. Add sample data:

   **Creating Transport Types** (if not auto-created):
   - BUS
   - TRAIN
   - FLIGHT

   **Creating Routes**:
   - Add at least one route with source city and destination city

   **Creating Transports**:
   - Select transport type
   - Enter name, operator, total seats, base price

   **Creating Route Schedules**:
   - Select transport and route
   - Set departure and arrival times
   - Mark as active

## Web Application URLs

### Public Pages
- **Home**: http://127.0.0.1:8000/
- **Register**: http://127.0.0.1:8000/auth/register/
- **Login**: http://127.0.0.1:8000/auth/login/

### User Pages (Login Required)
- **Profile**: http://127.0.0.1:8000/auth/profile/
- **My Bookings**: http://127.0.0.1:8000/booking/history/
- **My Waiting List**: http://127.0.0.1:8000/booking/my-waiting-list/
- **Search**: http://127.0.0.1:8000/search/

### Admin Pages (Admin Login Required)
- **Admin Dashboard**: http://127.0.0.1:8000/admin/dashboard/
- **Manage Schedules**: http://127.0.0.1:8000/admin/schedules/
- **Manage Transports**: http://127.0.0.1:8000/admin/transports/
- **Django Admin**: http://127.0.0.1:8000/admin/

## Testing the Application

### 1. Register a New User
- Go to `/auth/register/`
- Fill in all required fields
- Submit

### 2. Login
- Go to `/auth/login/`
- Use your registered credentials

### 3. Search Tickets
- Click "Find Your Perfect Journey" on home page
- Select source city, destination city, and travel date
- Click "Search Tickets"

### 4. Book a Ticket
- Click "Book Now" on a transport
- Select your seat from the interactive seat layout
- Enter passenger details
- Complete booking

### 5. View Bookings
- Go to "My Bookings" in navigation
- View all your bookings
- Click "View Details" for more information
- Cancel if you wish (before departure)

### 6. Waiting List
- If all seats are booked, you can "Join Waiting List"
- View your waiting list entries in "Waiting List"

## Application Features

### Color Theme
The entire application uses a beautiful **Pastel Purple** theme with:
- Lavender backgrounds
- Soft purple buttons and headers
- Blush pink accents
- Mint green success states

### Responsive Design
- Works on desktop, tablet, and mobile
- Bootstrap 5 framework
- Mobile-friendly navigation

### Security
- Password hashing (Django default)
- User authentication required
- Admin-only features protected
- CSRF protection on all forms

## Database Schema

### Main Tables
- **users_userprofile**: Extended user information
- **transport_transporttype**: Bus, Train, Flight
- **transport_transport**: Individual transports
- **transport_route**: Routes with cities
- **transport_routeschedule**: Schedules
- **transport_seat**: Individual seats
- **booking_booking**: Ticket bookings
- **booking_waitinglist**: Waiting list entries
- **booking_ticket**: Ticket details
- **booking_review**: User reviews

## Customization

### Change Database
To use PostgreSQL instead of SQLite:

1. Install PostgreSQL driver:
   ```bash
   pip install psycopg2-binary
   ```

2. Update `ticket_system/settings.py`:
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.postgresql',
           'NAME': 'ticket_booking',
           'USER': 'postgres',
           'PASSWORD': 'your_password',
           'HOST': 'localhost',
           'PORT': '5432',
       }
   }
   ```

3. Run migrations:
   ```bash
   python manage.py migrate
   ```

### Change Port
```bash
python manage.py runserver 8001
```

### Modify Color Scheme
Edit the CSS variables in `templates/base.html` under the `:root` selector.

## Common Issues & Solutions

### Issue: ModuleNotFoundError
**Solution**: Make sure all packages are installed:
```bash
pip install -r requirements.txt
```

### Issue: Database locked
**Solution**: Delete db.sqlite3 and run migrations again:
```bash
rm db.sqlite3
python manage.py migrate
```

### Issue: Port already in use
**Solution**: Use a different port:
```bash
python manage.py runserver 8001
```

### Issue: Static files not loading
**Solution**: Collect static files:
```bash
python manage.py collectstatic
```

## Project Statistics

- **3 Django Apps**: users, transport, booking
- **10 Models**: User data, Transports, Bookings, Waiting List
- **15+ Views**: User management, Search, Booking, Admin
- **12+ Templates**: Full UI with Pastel Purple theme
- **1000+ Lines of Code**: Views, Models, Utilities
- **Responsive Design**: Mobile, Tablet, Desktop compatible

## Support & Maintenance

For updates and improvements:
1. Check Django documentation: https://docs.djangoproject.com/
2. Review code comments and docstrings
3. Test all features before deployment

## Next Steps

1. Customize the color scheme if desired
2. Add sample data through admin panel
3. Test all booking features
4. Implement email notifications (optional)
5. Add payment gateway integration (optional)
6. Deploy to production server

---

Enjoy your Ticket Booking System! 🎫✨
