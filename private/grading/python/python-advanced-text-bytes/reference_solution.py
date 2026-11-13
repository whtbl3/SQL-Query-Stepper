payload = bytes.fromhex(input())
try:
    print(payload.decode("utf-8"))
except UnicodeDecodeError:
    print("invalid")

