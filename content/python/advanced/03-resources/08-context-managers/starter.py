from contextlib import contextmanager
@contextmanager
def session():
    pass  # TODO
mode = input()
try:
    with session():
        if mode == "fail":
            raise ValueError("bad record")
        print("work")
except ValueError:
    print("handled")
