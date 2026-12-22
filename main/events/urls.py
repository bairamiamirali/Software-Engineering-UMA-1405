from django.urls import path
from . import views

urlpatterns = [
    path('', views.event_list, name='event_list'),
    path('event/<int:pk>/', views.event_detail, name='event_detail'),

    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),

    path('event/<int:pk>/register/', views.register_event, name='register_event'),
    path('event/<int:pk>/unregister/', views.unregister_event, name='unregister_event'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('event/create/', views.event_create, name='event_create'),
    path('event/<int:pk>/edit/', views.event_edit, name='event_edit'),
    path('event/<int:pk>/delete/', views.event_delete, name='event_delete'),
    path('event/<int:pk>/feedback/', views.add_feedback, name='add_feedback'),
    path('ai/chat/', views.ai_chat, name='ai_chat'),
]







