from django.urls import path
from . import views

app_name = 'booking'

urlpatterns = [
    path('select-seats/<int:schedule_id>/', views.select_seats, name='select_seats'),
    path('book-seat/<int:schedule_id>/', views.book_seat_ajax, name='book_seat_ajax'),
    path('details/<int:schedule_id>/', views.booking_details, name='booking_details'),
    path('payment/<int:booking_id>/', views.payment, name='payment'),
    path('confirmation/<int:booking_id>/', views.booking_confirmation, name='booking_confirmation'),
    path('history/', views.booking_history, name='booking_history'),
    path('detail/<int:booking_id>/', views.booking_detail, name='booking_detail'),
    path('cancel/<int:booking_id>/', views.cancel_booking_view, name='cancel_booking'),
    path('waiting-list/<int:schedule_id>/', views.waiting_list_view, name='waiting_list'),
    path('my-waiting-list/', views.my_waiting_list, name='my_waiting_list'),
]
