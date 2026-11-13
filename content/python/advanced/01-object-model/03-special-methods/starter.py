class Item:
    def __init__(self, code):
        self.code = code

    pass  # TODO

first = Item(input())
second = Item(input())
print(repr(first))
print(first == second)
