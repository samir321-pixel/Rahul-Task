from django.db import models

class Student(models.Model):  # STUDENT
    name = models.CharField(max_length=100)
    rollno = models.IntergerField()
  
class Teacher(models.Model):  # TEACHER
    name = models.CharField(max_length=100)
    ID = models.IntergerField()

class common(models.Model):
    name = models.CharField(max_length=100)
    class Meta:
        abstract = True

class Student(common):
    rollno = models.IntegerField()  
  
class Teacher(common):
    ID = models.IntegerField()


