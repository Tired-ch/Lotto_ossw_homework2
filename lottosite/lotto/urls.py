from django.urls import path, include
from . import views

urlpatterns = [
    path('', views.main_page, name='main'),

    path('my-page/', views.my_page, name='my_page'),

    path('signup/', views.signup_view, name='signup'),

    path('', include('django.contrib.auth.urls')),
]