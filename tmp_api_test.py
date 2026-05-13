import requests

resp = requests.post(
    'http://127.0.0.1:8000/api/optimize-route/',
    json={'start': 'New York, NY', 'finish': 'Chicago, IL'},
)
print('STATUS', resp.status_code)
print('TEXT', resp.text)
print('JSON', None)
try:
    print('BODY', resp.json())
except Exception as e:
    print('JSON ERROR', e)
