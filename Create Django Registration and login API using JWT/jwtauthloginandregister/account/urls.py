from django.conf.urls import url
from django.urls import path
from .views import *
urlpatterns = [
      path('api/register', RegisterApi.as_view()),
      path('login/',UserLogin.as_view()),
      path('book/',BookSearch.as_view()),
]
