text = input()
try:
    count = int(text)
    if count < 0:
        raise ValueError("negative ticket count")
    print(count)
except ValueError:
    print("invalid")

