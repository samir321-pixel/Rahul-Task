from urllib import response
from django.http import HttpResponse
from django.shortcuts import render
from rest_framework.generics import ListCreateAPIView
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response
from .models import *
from .serializers import *

class Text(ListCreateAPIView):
    queryset = Demo.objects.all()
    serializer = DemoSerializer
    response = HttpResponse(content_type="text/plain")
    
