"""
Root API URL configuration.
"""
from django.urls import path, include

urlpatterns = [
    path('thoughts/', include('thinkr.api.thoughts.urls')),
    path('categories/', include('thinkr.api.categories.urls')),
]
