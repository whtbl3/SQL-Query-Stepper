class Upper:
    def apply(self, text: str) -> str:
        return text.upper()

class Reverse:
    def apply(self, text: str) -> str:
        return text[::-1]

class TransformCommand:
    def __init__(self, strategy, text: str):
        self.strategy = strategy
        self.text = text

    def execute(self) -> str:
        return self.strategy.apply(self.text)

mode = input().strip()
text = input()
strategy = Upper() if mode == "upper" else Reverse()
command = TransformCommand(strategy, text)
print(command.execute())
