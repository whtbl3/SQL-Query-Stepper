import sys
def clean(lines):
    for line in lines:
        value = line.strip()
        if value:
            yield value
print(next(clean(sys.stdin), "end"))
