import heapq
args = __import__('json').loads(input())
result = replay_credits(*args)
print(__import__('json').dumps(result, sort_keys=True))
