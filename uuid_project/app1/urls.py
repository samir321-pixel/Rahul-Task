from django.urls import path
from .import views

urlpatterns = [
    #path('contacts/<uuid:company>/', CompanyContactsListView.as_view(), name='contacts')
    path('api/products/',views.ProductListCreateAPIView.as_view()),
    path('api/products/<id>/',views.ProductRetrieveUpdateDestroyAPIView.as_view()),
]
