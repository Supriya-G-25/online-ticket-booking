from django.contrib import admin
from .models import TransportType, Transport, Route, RouteSchedule, Seat


@admin.register(TransportType)
class TransportTypeAdmin(admin.ModelAdmin):
    list_display = ('name',)
    ordering = ('name',)


@admin.register(Transport)
class TransportAdmin(admin.ModelAdmin):
    list_display = ('name', 'transport_type', 'operator_name', 'total_seats', 'base_price', 'is_active')
    list_filter = ('transport_type', 'is_active', 'created_at')
    search_fields = ('name', 'operator_name')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Transport Details', {
            'fields': ('transport_type', 'name', 'operator_name', 'description')
        }),
        ('Capacity & Pricing', {
            'fields': ('total_seats', 'base_price')
        }),
        ('Media & Status', {
            'fields': ('image', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ('source_city', 'destination_city', 'distance')
    search_fields = ('source_city', 'destination_city')
    list_filter = ('source_city', 'destination_city')


@admin.register(RouteSchedule)
class RouteScheduleAdmin(admin.ModelAdmin):
    list_display = ('transport', 'route', 'departure_time', 'arrival_time', 'is_active')
    list_filter = ('is_active', 'departure_time', 'transport__transport_type')
    search_fields = ('transport__name', 'route__source_city', 'route__destination_city')
    readonly_fields = ('created_at', 'updated_at')
    date_hierarchy = 'departure_time'


@admin.register(Seat)
class SeatAdmin(admin.ModelAdmin):
    list_display = ('route_schedule', 'seat_number', 'status')
    list_filter = ('status', 'route_schedule')
    search_fields = ('seat_number', 'route_schedule__transport__name')
