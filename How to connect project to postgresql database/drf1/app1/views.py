from django.shortcuts import render
from .models import Student
from .serializers import StudentSerializer
from rest_framework.renderers import JSONRenderer
from django.http import HttpResponse,JsonResponse

# Model Object -- Single Student Data
def student_detail(request,pk):
    stu = Student.objects.get(id=pk)
    # print(stu)
    my_serializer = StudentSerializer(stu)
    # print(my_serializer)
    json_data = JSONRenderer().render(my_serializer.data)
    # print(json_data)
    return HttpResponse(json_data,content_type = 'application/json')
    # return JsonResponse(my_serializer.data)

# Query Set -- All Student Data
def student_list(request):
    stu = Student.objects.all()
    my_serializer = StudentSerializer(stu,many=True)
    return JsonResponse(my_serializer.data, safe =False)





