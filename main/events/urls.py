from django.urls import path
from . import views

urlpatterns = [
    path('', views.event_list, name='event_list'),
    path('event/<int:pk>/', views.event_detail, name='event_detail'),

    path('login/', views.placeholder_view, name='login'),
    path('register/', views.placeholder_view, name='register'),
    path('logout/', views.placeholder_view, name='logout'),
    path('my-events/', views.placeholder_view, name='my_events'),
    path('tutor/dashboard/', views.placeholder_view, name='tutor_dashboard'),
    path('tutor/create-event/', views.placeholder_view, name='create_event'),
]







