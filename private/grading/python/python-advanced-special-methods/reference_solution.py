class Item:
    def __init__(self, code):
        self.code = code

    def __repr__(self):
        return f"Item({self.code!r})"

    def __eq__(self, other):
        if not isinstance(other, Item):
            return NotImplemented
        return self.code == other.code

first = Item(input())
second = Item(input())
print(repr(first))
print(first == second)
