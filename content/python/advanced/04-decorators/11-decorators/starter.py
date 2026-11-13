from functools import wraps
def trace(func):
    pass  # TODO

@trace
def award(score):
    return score + 5

print(award(int(input())))
print(award.__name__)
