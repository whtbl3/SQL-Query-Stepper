from datetime import datetime
args = __import__('json').loads(input())
result = summarize_logs(*args)
print(__import__('json').dumps(result, sort_keys=True))
