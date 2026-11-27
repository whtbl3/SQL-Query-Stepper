class ClockTime:
    def __init__(self, hour, minute):
        self.hour = hour
        self.minute = minute

    @staticmethod
    def is_valid(hour, minute):
        return False  # TODO

    @classmethod
    def from_text(cls, text):
        return cls(0, 0)  # TODO

    def display(self):
        return f"{self.hour:02d}:{self.minute:02d}"


text = input()
try:
    clock = ClockTime.from_text(text)
    print(clock.display())
except ValueError:
    print("invalid")
