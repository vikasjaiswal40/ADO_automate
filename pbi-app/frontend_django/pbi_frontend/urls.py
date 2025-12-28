"""
URL configuration for pbi_frontend app
"""
from django.urls import path
from django.contrib.auth.views import LogoutView
from . import views

app_name = 'pbi_frontend'

urlpatterns = [
    # Redirect root to dashboard (Django will handle login redirect)
    path('', views.dashboard, name='index'), 
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Feature Routes
    path('pbi-creation/', views.transform, name='transform'),  # Renamed route
    # Backward/Legacy route support
    path('transform/', views.transform, name='transform_legacy'),
    
    path('work-items/', views.pbi_list, name='pbi_list'),
    path('api/create-work-item/', views.create_work_item, name='create_work_item'),
    path('health/', views.health, name='health'),
]

