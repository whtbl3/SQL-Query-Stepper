from dataclasses import dataclass, field


@dataclass
class ReadingList:
    name: str
    titles: list[str] = field(default_factory=list)

    def add(self, title):
        pass  # TODO: append title to this instance's list


first = ReadingList("First")
second = ReadingList("Second")
first.add(input())
first.add(input())
second.add(input())
print(first)
print(second)
print(first == ReadingList("First", list(first.titles)))
