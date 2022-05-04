from unicodedata import name
from rest_framework import generics, permissions, mixins
from rest_framework.response import Response
from .serializers import RegisterSerializer, UserSerializer, UserLoginSerializer, BookSerializer
from django.contrib.auth.models import User
from rest_framework.generics import GenericAPIView
from rest_framework.decorators import APIView
from django.contrib.auth import authenticate
from django.contrib.auth import authenticate, login
from rest_framework.status import *
from django.contrib.messages import constants as messages
from rest_framework.filters import SearchFilter
from .models import Book
from rest_framework import generics
from django.contrib import messages

class RegisterApi(generics.ListAPIView):
    serializer_class = RegisterSerializer
    def post(self, request, *args,  **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({
            "user": UserSerializer(user,    context=self.get_serializer_context()).data,
            "message": "User Created Successfully.  Now perform Login to get your token",
        })

class UserLogin(generics.ListAPIView):
    # get method handler
    queryset = User.objects.all()
    serializer_class = UserLoginSerializer
    filter_backends = [SearchFilter, ]
    search_fields = ['first_name', 'roll']
    def post(self, request, *args, **kwargs):
        serializer_class = UserLoginSerializer(data=request.data)
        if serializer_class.is_valid(raise_exception=True):
            #return Response(serializer_class.data, status=HTTP_200_OK, "msg": "Login Successfully")
            #return Response("message": "Login Successfully","code": "HTTP_200_OK","user": serializerData)
            return Response(serializer_class.errors, status=HTTP_400_BAD_REQUEST)

# class UserLogin(generics.GenericAPIView):
#     def post(self, request, format=None):
#         serializer = UserLoginSerializer(data = request.data)
#         #serializer_class = UserLoginSerializer()
#         if serializer.is_valid(raise_exception=True):
#             username = serializer.data.get('username')
#             password = serializer.data.get('password')
#             authenticate(username=username, password=password)
#             if user is not None:
#                 return Response({'msg':'Login Success'},status=status.HTTP_200_OK)
#         return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)




# class UserLogin(generics.GenericAPIView):
#     serializer_class = UserLoginSerializer
#     def post(self,request,format):
#         serializer_class = UserLoginSerializer(data = request.data)
#         if serializer_class.is_valid():
#             return Response(serializer_class.data, status=HTTP_200_OK,format=None)
#         else:
#             return Response(serializer_class.errors,status=HTTP_400_BAD_REQUEST)

class BookSearch(generics.ListAPIView):
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    #permission_classes = (IsAuthenticated,)
    filter_backends = [SearchFilter,]
    search_fields = ['name','price','author']
    




# from django.contrib.auth import login
# from rest_framework import permissions
# from rest_framework.authtoken.serializers import AuthTokenSerializer
# from knox.views import LoginView as KnoxLoginView

# class LoginAPI(KnoxLoginView):
#     permission_classes = (permissions.AllowAny,)

#     def post(self, request, format=None):
#         serializer = UserLoginSerializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
#         user = serializer.validated_data['user']
#         login(request, user)
#         return super(LoginAPI, self).post(request, format=None)























