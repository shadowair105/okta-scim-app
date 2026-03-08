from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('logs/', views.logs_index, name='logs_index'),
    path('settings/', views.settings_index, name='settings_index'),
    path('groups/', views.groups_index, name='groups_index'),
    path('reset/', views.reset_database, name='reset_database'),
]
