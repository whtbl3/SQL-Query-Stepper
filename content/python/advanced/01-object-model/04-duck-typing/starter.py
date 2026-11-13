from io import StringIO
def send(target, message):
    pass  # TODO
memory = StringIO()
send(memory, input())
print(memory.getvalue(), end="")
