from django.urls import path
from . import views

app_name = 'transfer'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('', views.dashboard_view, name='dashboard'),
    path('transfers/', views.transfer_list_view, name='transfer_list'),
]