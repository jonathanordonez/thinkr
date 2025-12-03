from django.urls import path
from . import views

urlpatterns = [
    # Collection-level endpoints
    path('', views.thoughts_collection, name='thoughts-collection'),  # GET, POST

    # Item-level endpoints
    path('<int:thought_id>/', views.thoughts_detail, name='thoughts-detail'),  # GET, PUT, DELETE
]