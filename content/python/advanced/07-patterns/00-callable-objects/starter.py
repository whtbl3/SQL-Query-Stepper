class NumberedLabel:
    def __init__(self, prefix: str):
        self.prefix = prefix
        self.count = 0

    def __call__(self, text: str) -> str:
        pass  # TODO

prefix = input()
count = int(input())
label = NumberedLabel(prefix)
for _ in range(count):
    print(label(input()))
