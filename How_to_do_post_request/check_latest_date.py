import datetime
import pytz

# Current Date
list1 = ['2022-05-05 17:31:07.929196',
'2022-05-05 17:31:31.663860',
'2022-05-05 17:31:23.568882',
'2022-05-05 17:31:29.059073']

now = datetime.datetime.now(pytz.utc)
youngest = max(list1)
print(youngest)


# list1 = datetime.datetime.today() 
# print (list1)
# # # Previous Date
# Previous_Date = datetime.datetime.today() - datetime.timedelta(days=1) 
# print (Previous_Date)