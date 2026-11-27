from typing import Protocol

class Formatter(Protocol):
    def format(self, text: str) -> str:
        ...

class PlainFormatter:
    def format(self, text: str) -> str:
        return text

class UpperFormatter:
    def format(self, text: str) -> str:
        return text.upper()

def format_all(formatter: Formatter, items: list[str]) -> str:
    return " | ".join(formatter.format(item) for item in items)

mode = input().strip()
count = int(input())
items = [input() for _ in range(count)]
formatter = UpperFormatter() if mode == "upper" else PlainFormatter()
print(format_all(formatter, items))
