from django.urls import path
from . import views

# application namespace for reversing namespaced URLs
app_name = 'transport'

urlpatterns = [
    path('', views.home, name='home'),
    path('search/', views.search_transport, name='search'),
    path('schedule/<int:schedule_id>/', views.schedule_detail, name='schedule_detail'),
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/schedules/', views.manage_schedules, name='manage_schedules'),
    path('admin/transports/', views.manage_transports, name='manage_transports'),
]
