def missing_identifier(ids):
    missing = len(ids)
    for i, value in enumerate(ids):
        missing ^= i ^ value
    return missing


args = __import__("json").loads(input())
result = missing_identifier(*args)
print(__import__("json").dumps(result, sort_keys=True))
