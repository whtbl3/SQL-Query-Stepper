from io import StringIO
def send(target, message):
    target.write(message + "\n")
memory = StringIO()
send(memory, input())
print(memory.getvalue(), end="")
