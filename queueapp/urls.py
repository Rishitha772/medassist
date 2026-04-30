from django.urls import path
from . import views

urlpatterns = [

    # HOME PAGE (ADDED)
    path('', views.home, name='home'),

    # AUTHENTICATION
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),

    # PROFILE
    path('profile/', views.profile, name='profile'),

    # PATIENT FLOW
    path('booking/', views.booking, name='booking'),
    path('queue/', views.queue, name='queue'),

    # DOCTOR FLOW
    path('doctor-dashboard/', views.doctor_dashboard, name='doctor_dashboard'),
    path('next/', views.next_patient, name='next'),

    # RECORDS
    path('completed/', views.completed_patients, name='completed'),

]