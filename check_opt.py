import json

with open(r'C:\Users\willi\.gemini\antigravity\brain\e2ea5630-2b79-4183-8816-e433ca91390a\.system_generated\steps\122\output.txt', 'r', encoding='utf-8') as f:
    data = json.load(f)

for node in data["data"]["nodes"]:
    if node["id"] == "aafebaca-6ab1-46cc-8cb9-511baf5c9beb":
        print(f"paginate: {node['parameters'].get('paginate')}")
        print(f"paginationCompleteWhen: {node['parameters'].get('paginationCompleteWhen')}")
        print(f"options keys: {list(node['parameters'].get('options', {}).keys())}")
        print(f"options.pagination: {json.dumps(node['parameters'].get('options', {}).get('pagination'))}")
