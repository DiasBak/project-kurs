from django.shortcuts import render, get_object_or_404, redirect
from django.core.exceptions import ValidationError
from django.contrib.auth.decorators import login_required 
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import login 
from django.contrib.auth.forms import UserCreationForm 
from .models import Train, Carriage, Ticket 
from .forms import TicketForm, TrainForm # Убедитесь, что TrainForm создана в forms.py


# --- 1. РАСПИСАНИЕ И ПОИСК ПОЕЗДОВ ---
def train_list(request):
    from_station = request.GET.get('from', '')
    to_station = request.GET.get('to', '')
    trains = Train.objects.all()

    if from_station:
        trains = trains.filter(departure_station__icontains=from_station)
    if to_station:
        trains = trains.filter(destination_station__icontains=to_station)
    
    return render(request, 'apps/train_list.html', {
        'trains': trains,
        'from_station': from_station,
        'to_station': to_station
    })


# --- 2. ДЕТАЛИ ПОЕЗДА ---
def train_detail(request, train_id):
    train = get_object_or_404(Train, id=train_id)
    return render(request, 'apps/train_detail.html', {'train': train})


# --- 3. ПОКУПКА БИЛЕТА (Защищено авторизацией) ---
@login_required 
def buy_ticket(request, carriage_id):
    carriage = get_object_or_404(Carriage, id=carriage_id)
    
    if request.method == 'POST':
        form = TicketForm(request.POST)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.carriage = carriage
            # ПРИВЯЗЫВАЕМ БИЛЕТ К ТЕКУЩЕМУ ПОЛЬЗОВАТЕЛЮ:
            ticket.user = request.user 
            
            try:
                ticket.full_clean()
                ticket.save()
                return redirect('profile') # После успешной покупки отправляем в профиль
            except ValidationError as e:
                form.add_error(None, e)
    else:
        form = TicketForm()
        
    return render(request, 'apps/buy_ticket.html', {'form': form, 'carriage': carriage})


# --- 4. РЕДАКТИРОВАНИЕ РЕЙСА (Только для Диспетчера) ---
@staff_member_required
def edit_train(request, train_id):
    train = get_object_or_404(Train, id=train_id)
    if request.method == 'POST':
        form = TrainForm(request.POST, instance=train)
        if form.is_valid():
            form.save()
            return redirect('train_list')
    else:
        form = TrainForm(instance=train)
    return render(request, 'apps/edit_train.html', {'form': form, 'train': train})


# --- 5. РЕГИСТРАЦИЯ ПОЛЬЗОВАТЕЛЯ ---
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user) # Автоматически авторизуем после регистрации
            return redirect('train_list')
    else:
        form = UserCreationForm()
        
    return render(request, 'apps/register.html', {'form': form})


# --- 6. ЛИЧНЫЙ КАБИНЕТ (Профиль) ---
@login_required
def profile(request):
    # Достаем все билеты только для текущего авторизованного пользователя
    user_tickets = Ticket.objects.filter(user=request.user)
    return render(request, 'apps/profile.html', {'tickets': user_tickets})


# --- 7. ОТМЕНА БИЛЕТА ---
@login_required
def cancel_ticket(request, ticket_id):
    # Убеждаемся, что билет принадлежит именно этому пользователю
    ticket = get_object_or_404(Ticket, id=ticket_id, user=request.user)
    
    if request.method == 'POST':
        ticket.delete()
        
    return redirect('profile')


# --- 8. СЕКРЕТНЫЙ ПЕРЕКЛЮЧАТЕЛЬ РОЛЕЙ (Для защиты курсовой) ---
@login_required
def toggle_staff_status(request):
    # Берем текущего пользователя
    user = request.user
    # Меняем его статус на противоположный
    user.is_staff = not user.is_staff
    user.save()
    # Возвращаем обратно в профиль
    return redirect('profile')

# --- ДОБАВЛЕНИЕ НОВОГО РЕЙСА (Только для Диспетчера) ---
@staff_member_required
def add_train(request):
    if request.method == 'POST':
        form = TrainForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('train_list')
    else:
        form = TrainForm()
    return render(request, 'apps/add_train.html', {'form': form})

# --- УДАЛЕНИЕ РЕЙСА (Только для Диспетчера) ---
@staff_member_required
def delete_train(request, train_id):
    train = get_object_or_404(Train, id=train_id)
    if request.method == 'POST':
        train.delete()
        return redirect('train_list')
    return render(request, 'apps/delete_train.html', {'train': train})