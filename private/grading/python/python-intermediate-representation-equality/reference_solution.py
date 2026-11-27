class BadgeKey:
    def __init__(self, name, level):
        self.name = name
        self.level = level

    def __repr__(self):
        return f"BadgeKey({self.name!r}, {self.level})"

    def __str__(self):
        return f"{self.name}#{self.level}"

    def __eq__(self, other):
        if not isinstance(other, BadgeKey):
            return NotImplemented
        return (self.name, self.level) == (other.name, other.level)

    def __hash__(self):
        return hash((self.name, self.level))


first = BadgeKey(input(), int(input()))
second = BadgeKey(input(), int(input()))
print(repr(first))
print(str(first))
print(first == second)
print(len({first, second}))
