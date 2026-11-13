from contextlib import contextmanager
@contextmanager
def session():
    print("open")
    try:
        yield
    finally:
        print("close")
mode = input()
try:
    with session():
        if mode == "fail":
            raise ValueError("bad record")
        print("work")
except ValueError:
    print("handled")
