from unicodedata import category, name
import requests


# if data({'category':{'departments':{'name':'Milieubeheer'}}) == True:
#     print("name")
# x = requests.get(data=myobj)
# print(x('name':'Milieubeheer'))
import json

with open('json_data.json', 'r') as json_file:
	json_load = json.load(json_file)

# print(json_load)
print(json_load['category']['departments'][0]['name'])
