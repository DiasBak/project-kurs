from django.contrib import admin
from .models import Train, RouteStation, Carriage, Ticket

class RouteStationInline(admin.TabularInline):
    model = RouteStation
    extra = 1

class CarriageInline(admin.TabularInline):
    model = Carriage
    extra = 1

@admin.register(Train)
class TrainAdmin(admin.ModelAdmin):
    list_display = ('number', 'departure_station', 'destination_station', 'departure_datetime', 'arrival_datetime', 'total_seats', 'free_seats')
    readonly_fields = ('travel_time', 'arrival_datetime', 'total_carriages', 'total_seats', 'free_seats')
    inlines = [RouteStationInline, CarriageInline]

@admin.register(Carriage)
class CarriageAdmin(admin.ModelAdmin):
    list_display = ('number', 'train', 'type', 'is_non_smoking', 'total_seats', 'free_seats', 'base_ticket_price', 'total_revenue')
    readonly_fields = ('total_seats', 'free_seats', 'base_ticket_price', 'total_revenue')
    list_filter = ('type', 'is_non_smoking', 'train')

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('carriage', 'seat_number', 'is_child', 'includes_baggage', 'final_price')
    readonly_fields = ('final_price',)
    list_filter = ('is_child', 'includes_baggage', 'carriage__train')