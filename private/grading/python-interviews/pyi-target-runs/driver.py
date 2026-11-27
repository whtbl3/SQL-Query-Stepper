from collections import Counter
args = __import__('json').loads(input())
result = count_target_runs(*args)
print(__import__('json').dumps(result, sort_keys=True))
