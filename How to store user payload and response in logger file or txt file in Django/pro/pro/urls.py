from django.contrib import admin
from django.urls import path,include
from app1 import views


urlpatterns = [
    path('admin/', admin.site.urls),
    # path('studentapi/',views.StudentList.as_view()),
    path('',include('app1.urls')),
]
