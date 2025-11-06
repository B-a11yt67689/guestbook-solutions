from django.urls import path
from .views import reviews_handler

urlpatterns = [
    path('reviews', reviews_handler),
]
