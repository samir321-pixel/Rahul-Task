from turtle import title
from rest_framework import serializers
from .models import *


# class ProductSerializer(serializers.ModelSerializer):
#     title = serializers.Field(read_only=True)
#     class Meta:
#         model = Product
#         fields = ['id','title','price']

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id','title','price']





        

