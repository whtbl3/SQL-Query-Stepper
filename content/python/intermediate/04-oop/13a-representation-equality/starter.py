class BadgeKey:
    def __init__(self, name, level):
        self.name = name
        self.level = level

    def __repr__(self):
        return ""  # TODO

    def __str__(self):
        return ""  # TODO

    def __eq__(self, other):
        return False  # TODO

    def __hash__(self):
        return 0  # TODO


first = BadgeKey(input(), int(input()))
second = BadgeKey(input(), int(input()))
print(repr(first))
print(str(first))
print(first == second)
print(len({first, second}))
