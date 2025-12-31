from django.urls import path
from . import views



urlpatterns = [
    path('', views.index, name='index'),
    
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    # path('signup/', views.signup_view, name='signup_view'),
    path('signup/', views.signup_view, name='signup'),
    path('launch-chrome/', views.launch_chrome, name='launch_chrome'),
    path('run-scraper/', views.run_scraper, name='run_scraper'),
    path('reset-database/', views.reset_database, name='reset_database'),
    path('toggle-pause/', views.toggle_pause, name='toggle_pause'),




    
    
]




