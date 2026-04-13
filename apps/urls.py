from django.urls import path
from django.contrib.auth import views as auth_views 
from . import views

urlpatterns = [
    path('', views.train_list, name='train_list'),
    path('train/<int:train_id>/', views.train_detail, name='train_detail'),
    
    # ДОБАВЬТЕ ЭТУ СТРОЧКУ СЮДА:
    path('train/<int:train_id>/edit/', views.edit_train, name='edit_train'),
    
    path('carriage/<int:carriage_id>/buy/', views.buy_ticket, name='buy_ticket'),
    path('register/', views.register, name='register'),
    path('profile/', views.profile, name='profile'),
    path('login/', auth_views.LoginView.as_view(template_name='apps/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout'),
    path('ticket/<int:ticket_id>/cancel/', views.cancel_ticket, name='cancel_ticket'),
    path('toggle-role/', views.toggle_staff_status, name='toggle_staff'),
    path('train/add/', views.add_train, name='add_train'),
    path('train/<int:train_id>/delete/', views.delete_train, name='delete_train'),
]