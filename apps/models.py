from django.contrib.auth.models import User
from django.db import models
from django.core.exceptions import ValidationError
from datetime import timedelta

class Train(models.Model):
    number = models.CharField(max_length=20, unique=True, verbose_name="Номер поезда")
    departure_station = models.CharField(max_length=100, verbose_name="Станция отправления")
    destination_station = models.CharField(max_length=100, verbose_name="Станция назначения")
    departure_datetime = models.DateTimeField(verbose_name="Дата и время отправления")

    class Meta:
        verbose_name = "Поезд"
        verbose_name_plural = "Поезда"

    def __str__(self):
        return f"Поезд {self.number}: {self.departure_station} - {self.destination_station}"

    @property
    def travel_time(self):
        """Вычисляет общее время в пути на основе станций маршрута"""
        stations = self.stations.all()
        total_time = timedelta()
        for station in stations:
            if station.time_to_next:
                total_time += station.time_to_next
        return total_time

    @property
    def arrival_datetime(self):
        """Вычисляет время прибытия"""
        return self.departure_datetime + self.travel_time

    @property
    def total_carriages(self):
        return self.carriages.count()

    @property
    def total_seats(self):
        return sum(carriage.total_seats for carriage in self.carriages.all())

    @property
    def free_seats(self):
        return sum(carriage.free_seats for carriage in self.carriages.all())


class RouteStation(models.Model):
    train = models.ForeignKey(Train, on_delete=models.CASCADE, related_name='stations', verbose_name="Поезд")
    name = models.CharField(max_length=100, verbose_name="Название станции")
    order = models.PositiveIntegerField(verbose_name="Порядковый номер (0 - отправление)")
    is_terminal = models.BooleanField(default=False, verbose_name="Конечная станция")
    time_to_next = models.DurationField(null=True, blank=True, verbose_name="Время до следующей станции")

    class Meta:
        verbose_name = "Станция маршрута"
        verbose_name_plural = "Станции маршрута"
        ordering = ['order']

    def clean(self):
        if self.is_terminal and self.time_to_next is not None:
            raise ValidationError("У конечной станции не может быть времени до следующей станции.")
        if not self.is_terminal and self.time_to_next is None:
            raise ValidationError("Для промежуточной станции необходимо указать время до следующей.")


class Carriage(models.Model):
    TYPE_CHOICES = [
        ('coupe', 'Купе'),
        ('berth', 'Плацкарт'),
        ('seating', 'Общий'),
    ]
    train = models.ForeignKey(Train, on_delete=models.CASCADE, related_name='carriages', verbose_name="Поезд")
    number = models.PositiveIntegerField(verbose_name="Номер вагона")
    type = models.CharField(max_length=20, choices=TYPE_CHOICES, verbose_name="Тип вагона")
    conductor = models.CharField(max_length=100, verbose_name="ФИО проводника")
    is_non_smoking = models.BooleanField(default=True, verbose_name="Для некурящих")

    class Meta:
        verbose_name = "Вагон"
        verbose_name_plural = "Вагоны"
        unique_together = ('train', 'number')

    def __str__(self):
        return f"Вагон {self.number} ({self.get_type_display()}) - Поезд {self.train.number}"

    @property
    def total_seats(self):
        seats = {'coupe': 40, 'berth': 60, 'seating': 90}
        return seats.get(self.type, 0)

    @property
    def free_seats(self):
        sold_tickets = self.tickets.count()
        return self.total_seats - sold_tickets

    @property
    def base_ticket_price(self):
        prices = {'seating': 10, 'berth': 15, 'coupe': 25}
        price = prices.get(self.type, 0)
        if not self.is_non_smoking:
            price *= 1.25 # Увеличение на 25% для курящих
        return price
        
    @property
    def total_revenue(self):
        return sum(ticket.final_price for ticket in self.tickets.all())


class Ticket(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tickets', verbose_name="Пассажир", null=True, blank=True)
    carriage = models.ForeignKey(Carriage, on_delete=models.CASCADE, related_name='tickets', verbose_name="Вагон")
    seat_number = models.PositiveIntegerField(verbose_name="Номер места")
    is_child = models.BooleanField(default=False, verbose_name="Детский билет")
    includes_baggage = models.BooleanField(default=False, verbose_name="Включает багаж")
    passenger_name = models.CharField(max_length=100, verbose_name="ФИО пассажира")
    passport_number = models.CharField(max_length=20, verbose_name="ИИН или Номер телефона")
    purchase_date = models.DateTimeField(auto_now_add=True, verbose_name="Дата покупки")

    class Meta:
        verbose_name = "Билет"
        verbose_name_plural = "Билеты"
        unique_together = ('carriage', 'seat_number')

    def clean(self):
        if hasattr(self, 'carriage') and self.carriage_id is not None:
            if self.seat_number > self.carriage.total_seats:
                raise ValidationError(f"В этом вагоне всего {self.carriage.total_seats} мест.")
                
        if self.is_child and self.includes_baggage:
            raise ValidationError("Детский билет не может включать отдельный багаж.")

    @property
    def final_price(self):
        base_price = self.carriage.base_ticket_price
        if self.is_child:
            return base_price * 0.5 # Скидка 50%
        if self.includes_baggage:
            return base_price * 1.20 # Наценка 20%
        return base_price