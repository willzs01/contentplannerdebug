import json

path = 'C:/Users/willi/.gemini/antigravity/brain/2d6f031e-5f00-44a8-920f-7f912904695b/.system_generated/steps/137/output.txt'

with open(path, 'r', encoding='utf-8') as f:
    resp = json.load(f)

nodes = resp['data']['nodes']

scheduler_code = next(n['parameters']['jsCode'] for n in nodes if n['name'] == 'Scheduler logic')

# The pagination settings to inject
pagination_json = {
    "pagination": {
        "paginationMode": "updateBody",
        "parameters": {
            "parameters": []
        },
        "paginationCompleteWhen": "other",
        "completeExpression": "={{ $response.body.has_more === false }}"
    }
}

print("=== SCHEDULER CODE ===")
print(scheduler_code)
print("======================")
