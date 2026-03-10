from django.urls import path
from . import views

urlpatterns = [
    path('', views.landing, name='landing'),
    path('signup/', views.user_signup, name='signup'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('citizen/', views.citizen_dashboard, name='citizen_dashboard'),
    path('report/', views.report_waste, name='report_waste'),
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('assign/<int:request_id>/', views.assign_collector, name='assign_collector'),
    path('update-status/<int:request_id>/', views.update_status, name='update_status'),
]
