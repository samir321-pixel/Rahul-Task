from .models import *
from rest_framework import generics
from rest_framework import status
from .serializers import *
from rest_framework.response import Response

class StudentList(generics.CreateAPIView):
    queryset = Student.objects.all()
    serializer_class = StudentSerializer
    
    def perform_create(self, serializer):        
        serializer = self.get_serializer(data=self.request.data)
        if serializer.is_valid():
            print(self.request.data)
            file1 = open("myfile.txt","a")
            #file1.writelines(self.request.data)
            text = {
                'name':self.request.data['name'],
                'roll':self.request.data['roll'],
                'city':self.request.data['city'],
                'passby':self.request.data['passby']
            }
           
            file1.write(f"{str(text)} \n \n")
            file1.close()
            print()
            return Response(serializer.data,status=status.HTTP_201_CREATED)
        else:    
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
