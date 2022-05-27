import requests

response = requests.get('https://api.github.com/')

print(response)
  
# print request status_code
print(response.status_code)