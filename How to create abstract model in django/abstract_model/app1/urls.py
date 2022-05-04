from django.urls import path
from app1.views import *

urlpatterns = [
    path('contacts/<uuid:id>/', CompanyContactsListView.as_view(), name='contacts'),
    path('contact_create/',CampanyCreateView.as_view()),
]
