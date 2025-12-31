from dashboard import views

from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views


urlpatterns = [
    path('', views.index, name='index'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('signup/', views.signup_view, name='signup'),
    path('export/csv/', views.export_csv, name='export_csv'),
    path('export/xlsx/', views.export_xlsx, name='export_xlsx'),
    path('run-scraper/', views.run_scraper, name='run_scraper'),
   path('quit-scraper/', views.quit_scraper, name='quit_scraper'),
   path('get-scraper-logs/', views.get_scraper_logs, name='get_scraper_logs'),
   path('toggle-pause/', views.toggle_pause, name='toggle_pause'),










]
