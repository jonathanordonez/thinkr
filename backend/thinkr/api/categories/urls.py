"""
URL configuration for Category API endpoints.
"""
from django.urls import path
from . import views

urlpatterns = [
    path('', views.categories_collection, name='categories-collection'),
    path('<int:category_id>/', views.categories_detail, name='categories-detail'),
]
