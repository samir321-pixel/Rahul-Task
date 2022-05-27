import requests

url = 'http://127.0.0.1:8000/bookcreate'
# myobj = {'name':'maths','author':'Unknown','price':'1700'}

# x = requests.post(url, data = myobj)
# x = requests.post(url, json = myobj)
x = requests.get(url)
print(x.text)

