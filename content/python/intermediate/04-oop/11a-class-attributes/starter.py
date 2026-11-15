class Entry:
    prefix = "E"
    issued = 0

    def __init__(self, name):
        self.name = name
        self.number = 0  # TODO: use and advance the shared counter

    def code(self):
        return ""  # TODO: format the entry code


count = int(input())
entries = [Entry(input()) for _ in range(count)]
for entry in entries:
    print(entry.code())
print(Entry.issued)
