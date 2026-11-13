import json
config = json.loads(input())
scores = config["scores"]
print(json.dumps({"count": len(scores), "total": sum(scores)}, sort_keys=True))

