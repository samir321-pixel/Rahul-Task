#from django.test import TestCase
from .models import *
from rest_framework.response import Response
import schedule
import time
import sched


def test():
    queryset = Demo.objects.filter(active=False)
    print("It is running")
    for i in queryset:
        i.active = True
        i.save()
    


schedule.every(10).seconds.do(test)


while True:
    try:
        schedule.run_pending()
        time.sleep(2)
    except Exception as e:
        print("Exception occured",e)


