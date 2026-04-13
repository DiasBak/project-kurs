import random
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from apps.models import Train, RouteStation, Carriage

class Command(BaseCommand):
    help = 'Автоматически заполняет базу данных случайными поездами и вагонами'

    def handle(self, *args, **kwargs):
        self.stdout.write("Удаляем старые данные (чтобы не было дублей)...")
        Train.objects.all().delete()

        cities = ['Астана', 'Алматы', 'Шымкент', 'Караганда', 'Актобе', 'Тараз', 'Павлодар', 'Усть-Каменогорск']
        carriage_types = ['coupe', 'berth', 'seating']
        conductors = ['Иванов И.И.', 'Ахметов А.А.', 'Смирнова В.В.', 'Оспанов О.О.', 'Ким Д.С.']

        self.stdout.write("Создаем поезда...")
        for i in range(1, 11): # Создадим 10 поездов
            # Выбираем случайные города
            route = random.sample(cities, 3) 
            departure_city = route[0]
            intermediate_city = route[1]
            destination_city = route[2]

            # Случайное время отправления (от сегодня до +10 дней)
            dep_time = timezone.now() + timedelta(days=random.randint(0, 10), hours=random.randint(0, 23))

            # 1. Создаем поезд
            train = Train.objects.create(
                number=f"{random.randint(10, 99)}{random.choice(['Т', 'Ц', 'А'])}",
                departure_station=departure_city,
                destination_station=destination_city,
                departure_datetime=dep_time
            )

            # 2. Создаем станции маршрута
            RouteStation.objects.create(
                train=train, name=departure_city, order=0, is_terminal=False,
                time_to_next=timedelta(hours=random.randint(2, 6), minutes=30)
            )
            RouteStation.objects.create(
                train=train, name=intermediate_city, order=1, is_terminal=False,
                time_to_next=timedelta(hours=random.randint(2, 8))
            )
            RouteStation.objects.create(
                train=train, name=destination_city, order=2, is_terminal=True,
                time_to_next=None
            )

            # 3. Прицепляем вагоны (от 3 до 8 вагонов к каждому поезду)
            for carriage_num in range(1, random.randint(4, 9)):
                Carriage.objects.create(
                    train=train,
                    number=carriage_num,
                    type=random.choice(carriage_types),
                    conductor=random.choice(conductors),
                    is_non_smoking=random.choice([True, True, False]) # Чаще будут некурящие
                )

        self.stdout.write(self.style.SUCCESS(f'Успех! База данных заполнена. Создано 10 поездов со станциями и вагонами.'))