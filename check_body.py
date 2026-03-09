import json
with open(r'C:\Users\willi\.gemini\antigravity\brain\e2ea5630-2b79-4183-8816-e433ca91390a\.system_generated\steps\122\output.txt', 'r', encoding='utf-8') as f:
    data = json.load(f)
for node in data["data"]["nodes"]:
    if node["id"] in ["aafebaca-6ab1-46cc-8cb9-511baf5c9beb", "85590a7c-89b3-4801-abd0-d7ca6b724693"]:
        print(f"--- Node: {node['name']} ---")
        print(f"jsonBody:\n{node['parameters'].get('jsonBody')}")
        print("-------")
