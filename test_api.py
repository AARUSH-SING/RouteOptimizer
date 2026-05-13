import requests
import json

url = "http://127.0.0.1:8000/api/optimize-route/"
payload = {
    "start": "New York, NY",
    "finish": "Chicago, IL"
}

print("Sending POST request to:", url)
print("Payload:", json.dumps(payload, indent=2))
print("-" * 60)

try:
    response = requests.post(url, json=payload)
    print(f"Status Code: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}")
    print(f"Response Body:\n{response.text}")
    
    if response.status_code == 200:
        print("\n✅ Request successful!")
        print(json.dumps(response.json(), indent=2))
    else:
        print(f"\n❌ Request failed with status {response.status_code}")
        try:
            print("Response JSON:", json.dumps(response.json(), indent=2))
        except:
            print("Could not parse JSON response")
            
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()