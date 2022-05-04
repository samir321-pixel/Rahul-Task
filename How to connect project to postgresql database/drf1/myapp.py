import requests

# Which url
URL = "http://127.0.0.1:8000/studentinfo/3"

# We send get request
r = requests.get(url = URL)

# Extract data into json
data = r.json()

print(data)


