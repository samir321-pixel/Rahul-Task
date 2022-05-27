from django.shortcuts import render
from . models import Book
from . serializers import BookSerializer
from rest_framework import generics
from rest_framework.generics import ListAPIView, ListCreateAPIView

class BookList(generics.ListAPIView):
    queryset = Book.objects.all()
    serializer_class = BookSerializer

class BookCreate(generics.ListCreateAPIView):
    queryset = Book.objects.all()
    serializer_class = BookSerializer
