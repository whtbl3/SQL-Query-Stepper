class Upper:
    def apply(self, text: str) -> str:
        pass  # TODO

class Reverse:
    def apply(self, text: str) -> str:
        pass  # TODO

class TransformCommand:
    def __init__(self, strategy, text: str):
        self.strategy = strategy
        self.text = text

    def execute(self) -> str:
        pass  # TODO

mode = input().strip()
text = input()
strategy = Upper() if mode == "upper" else Reverse()
command = TransformCommand(strategy, text)
print(command.execute())
