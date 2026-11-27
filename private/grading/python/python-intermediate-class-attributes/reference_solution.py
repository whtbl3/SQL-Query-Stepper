class Entry:
    prefix = "E"
    issued = 0

    def __init__(self, name):
        self.name = name
        Entry.issued += 1
        self.number = Entry.issued

    def code(self):
        return f"{Entry.prefix}{self.number}:{self.name}"


count = int(input())
entries = [Entry(input()) for _ in range(count)]
for entry in entries:
    print(entry.code())
print(Entry.issued)
