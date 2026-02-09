
import urllib.request
import json

# Try production URL (remove -test)
url = 'https://mrboog.app.n8n.cloud/webhook/c9139df7-ce40-4f15-9095-56d3f3007bd3'
payload = {'message': 'Hello from Python urllib'}
data = json.dumps(payload).encode('utf-8')

req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})

try:
    print(f"Sending request to {url}...")
    with urllib.request.urlopen(req) as response:
        print(f"Status Code: {response.getcode()}")
        print(f"Response: {response.read().decode('utf-8')}")
except Exception as e:
    print(f"Error: {e}")
