from functools import wraps
def trace(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print("running")
        return func(*args, **kwargs)
    return wrapper

@trace
def award(score):
    return score + 5

print(award(int(input())))
print(award.__name__)
