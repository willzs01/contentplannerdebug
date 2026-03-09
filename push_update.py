import json
import urllib.request
import os

workflow_path = "C:/Users/willi/OneDrive/Desktop/contentplannerdebug/ready_for_import/Inline_Fixed_Planner.json"
with open(workflow_path, 'r', encoding='utf-8') as f:
    wf = json.load(f)

# N8N API URL for local desktop (typically 5678)
n8n_url = os.environ.get("N8N_API_URL", "http://localhost:5678/api/v1")
n8n_key = os.environ.get("N8N_API_KEY", "")

workflow_id = "9Gfio56GErBAPeIj"
endpoint = f"{n8n_url.rstrip('/')}/workflows/{workflow_id}"

payload = {
    "name": "Content planner prod.env",
    "nodes": wf['nodes'],
    "connections": wf['connections'],
    "settings": {}
}

data = json.dumps(payload).encode('utf-8')

headers = {
    'Content-Type': 'application/json',
    'Accept': 'application/json'
}

if n8n_key:
    headers['X-N8N-API-KEY'] = n8n_key

req = urllib.request.Request(endpoint, data=data, method='PUT', headers=headers)

try:
    with urllib.request.urlopen(req) as response:
        result = response.read().decode('utf-8')
        print(f"Success! Workflow updated. Response: {result[:200]}...")
except urllib.error.HTTPError as e:
    error_message = e.read().decode('utf-8')
    print(f"HTTP Error {e.code}: {error_message}")
except Exception as e:
    print(f"Failed to connect: {e}")
