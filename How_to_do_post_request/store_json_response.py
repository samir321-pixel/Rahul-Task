# import requests


# response = requests.get('https://api.github.com/')

# if response:
#     print('The status code of the response is %d' %response.status_code)
#     print('The JSON content is: \n%s' %response.json())
#     print('\nThe request is handled successfully.')

# else:
#     print('Invalid Response')

import requests
import json
response = requests.get('https://api.covid19api.com/summary')
# response_info = json.loads(response)
print(response.json())
