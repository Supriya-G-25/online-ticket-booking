from django.contrib import admin
from .models import Booking, WaitingList, Ticket, Review


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('ticket_id', 'user', 'passenger_name', 'status', 'price', 'paid', 'booking_date')
    list_filter = ('status', 'paid', 'booking_date', 'route_schedule__transport__transport_type')
    search_fields = ('ticket_id', 'user__username', 'passenger_name', 'passenger_email')
    readonly_fields = ('ticket_id', 'booking_date', 'cancelled_at')
    date_hierarchy = 'booking_date'
    fieldsets = (
        ('Ticket Information', {
            'fields': ('ticket_id', 'user', 'route_schedule', 'seat')
        }),
        ('Passenger Details', {
            'fields': ('passenger_name', 'passenger_phone', 'passenger_email', 'passenger_age')
        }),
        ('Booking Status', {
            'fields': ('status', 'price', 'paid', 'payment_id')
        }),
        ('QR Code', {
            'fields': ('has_generated_qr',)
        }),
        ('Timestamps', {
            'fields': ('booking_date', 'cancelled_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(WaitingList)
class WaitingListAdmin(admin.ModelAdmin):
    list_display = ('position', 'passenger_name', 'route_schedule', 'status', 'added_at')
    list_filter = ('status', 'added_at', 'route_schedule')
    search_fields = ('passenger_name', 'passenger_email', 'user__username')
    readonly_fields = ('added_at', 'confirmed_at')
    date_hierarchy = 'added_at'


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('booking', 'generated_at')
    search_fields = ('booking__ticket_id', 'booking__user__username')
    readonly_fields = ('generated_at',)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('booking', 'user', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('booking__ticket_id', 'user__username', 'comment')
    readonly_fields = ('created_at',)
    date_hierarchy = 'created_at'
