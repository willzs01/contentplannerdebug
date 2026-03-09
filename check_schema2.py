import json

with open(r'C:\Users\willi\.gemini\antigravity\brain\e2ea5630-2b79-4183-8816-e433ca91390a\.system_generated\steps\208\output.txt', 'r', encoding='utf-8') as f:
    schema = json.load(f)

for prop in schema.get('operations', []):
    pass
for prop in schema.get('commonProperties', []) + schema.get('requiredProperties', []):
    pass
    
def find_struct(node):
    if isinstance(node, dict):
        if node.get('name') == 'pagination':
            print("FOUND pagination property:")
            print(json.dumps(node, indent=2))
        for k, v in node.items():
            find_struct(v)
    elif isinstance(node, list):
        for item in node:
            find_struct(item)
            
find_struct(schema)
