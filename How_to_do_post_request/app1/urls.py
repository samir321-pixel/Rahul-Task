from django.urls import path
from app1 import views

urlpatterns = [
    path('booklist',views.BookList.as_view()),
    path('booklist/<int:id>',views.BookList.as_view()),
    path('bookcreate',views.BookCreate.as_view()),
]