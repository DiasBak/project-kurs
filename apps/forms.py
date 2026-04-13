from django import forms
from django.core.validators import RegexValidator
from .models import Ticket, Train



class TicketForm(forms.ModelForm):
    # Новое правило: либо 12 цифр, либо +7/8 и 10 цифр телефона
    document_validator = RegexValidator(
        regex=r'^(\d{12}|(\+7|8)\d{10})$',
        message="Введите корректный ИИН (12 цифр) или номер телефона (начинается с +7 или 8)"
    )

    # Обновляем поле в форме
    passport_number = forms.CharField(
        label='ИИН или Номер телефона',
        validators=[document_validator],
        widget=forms.TextInput(attrs={'placeholder': 'Например: 011222333444 или +77012345678'})
    )

    class Meta:
        model = Ticket
        fields = ['passenger_name', 'passport_number', 'seat_number', 'is_child', 'includes_baggage']
        labels = {
            'passenger_name': 'ФИО пассажира',
            'seat_number': 'Желаемое место',
            'is_child': 'Детский билет',
            'includes_baggage': 'Наличие багажа',
        }


class TrainForm(forms.ModelForm):
    class Meta:
        model = Train
        fields = ['departure_station', 'destination_station', 'departure_datetime'] 
        
        # Стилизуем под Bootstrap, чтобы форма была красивой
        widgets = {
            'departure_station': forms.TextInput(attrs={'class': 'form-control'}),
            'destination_station': forms.TextInput(attrs={'class': 'form-control'}),
            'departure_datetime': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
        }