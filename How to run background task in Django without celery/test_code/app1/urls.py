from urllib.parse import urlparse
from django.urls import path

from app1 import views

urlpatterns = [
    path('test',views.Text.as_view()),
    path('text',views.text),
]
