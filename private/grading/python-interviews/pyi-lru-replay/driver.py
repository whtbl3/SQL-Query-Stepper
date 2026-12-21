from collections import OrderedDict
args = __import__('json').loads(input())
result = replay_lru(*args)
print(__import__('json').dumps(result, sort_keys=True))
