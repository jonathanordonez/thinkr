from django.urls import path
from . import views

urlpatterns = [
    # Collection-level endpoints
    path('', views.thoughts_collection, name='thoughts-collection'),  # GET, POST

    # Item-level endpoints
    path('<int:thought_id>/', views.thoughts_detail, name='thoughts-detail'),  # GET, PUT, DELETE

    # Category management endpoints
    path('<int:thought_id>/categories/add/', views.add_thought_category, name='thought-category-add'),
    path('<int:thought_id>/categories/remove/', views.remove_thought_category, name='thought-category-remove'),
]