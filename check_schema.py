import json

with open(r'C:\Users\willi\.gemini\antigravity\brain\e2ea5630-2b79-4183-8816-e433ca91390a\.system_generated\steps\208\output.txt', 'r', encoding='utf-8') as f:
    schema = json.load(f)

# The result is details of the HttpRequest node
def find_pagination_params(properties):
    for prop in properties:
        if 'pagination' in prop['name'].lower():
            print(f"Prop: {prop['name']}")
            print(json.dumps(prop, indent=2))
        elif 'options' in prop.get('options', []):
            pass # deeper check
        if prop.get('options'):
            for opt in prop['options']:
                if 'pagination' in opt.get('name', '').lower() or 'pagination' in opt.get('value', '').lower():
                    print(f"Opt: {opt['name'] if 'name' in opt else opt['value']}")
                    print(json.dumps(opt, indent=2))

find_pagination_params(schema.get('properties', []))
if 'options' in schema:
    find_pagination_params(schema['options'])
if 'properties' not in schema:
    # Let's just dump all properties matching "paginat"
    print("Dumping all pagination mentions:")
    print(json.dumps([p for p in schema.get('commonProperties', []) if 'paginat' in p['name'].lower()], indent=2))
    print(json.dumps([p for p in schema.get('requiredProperties', []) if 'paginat' in p['name'].lower()], indent=2))
    print(json.dumps([p for p in schema.get('metadata', {}).get('properties', []) if isinstance(p, dict) and 'paginat' in p.get('name', '').lower()], indent=2))
    
    # Try fully searching the JSON for "pagination" keys
    def search(data, path):
        if isinstance(data, dict):
            for k, v in data.items():
                if 'paginat' in k.lower():
                    print(f"{path}.{k}", type(v))
                search(v, path + "." + k)
        elif isinstance(data, list):
            for i, v in enumerate(data):
                if isinstance(v, dict) and 'name' in v and 'paginat' in v.get('name', '').lower():
                    print(f"{path}[{i}].name = {v['name']}")
                    print(json.dumps(v, indent=2))
                search(v, f"{path}[{i}]")
    search(schema, "$")
