from abc import ABC, abstractmethod

class Formatter(ABC):
    @abstractmethod
    def format(self, text: str) -> str:
        ...

class UpperFormatter(Formatter):
    def format(self, text: str) -> str:
        return text.upper()

class PrefixFormatter(Formatter):
    def __init__(self, prefix: str):
        self.prefix = prefix

    def format(self, text: str) -> str:
        return self.prefix + text

mode = input().strip()
text = input()
formatter = UpperFormatter() if mode == "upper" else PrefixFormatter(mode)
print(formatter.format(text))
