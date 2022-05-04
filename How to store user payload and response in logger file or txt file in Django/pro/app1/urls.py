from django.urls import path
from app1.views import *

urlpatterns = [
    path('pro/',StudentList.as_view()),
]
