import json
import urllib.request
import os

workflow_path = "C:/Users/willi/OneDrive/Desktop/contentplannerdebug/ready_for_import/Inline_Fixed_Planner.json"
with open(workflow_path, 'r', encoding='utf-8') as f:
    wf = json.load(f)

# Ensure the new workflow has a distinct name
payload = {
    "name": "Content planner prod.env",
    "nodes": wf['nodes'],
    "connections": wf['connections'],
    "settings": {}
}

import http.client
import urllib.parse

# Get creds from env or use defaults if they exist. We don't have them in python script directly, 
# so we will write the payload to a JSON file and tell the AI to invoke the tool using this file via cat or something?
# Let's just create the payload file so the AI can read it and send the precise tool call if possible, or maybe
# wait, I can just use the MCP cli if it was available, but it's not. 

with open("C:/Users/willi/OneDrive/Desktop/contentplannerdebug/full_payload.json", "w", encoding="utf-8") as f:
    json.dump(payload, f)
