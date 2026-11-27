class ClockTime:
    def __init__(self, hour, minute):
        self.hour = hour
        self.minute = minute

    @staticmethod
    def is_valid(hour, minute):
        return 0 <= hour <= 23 and 0 <= minute <= 59

    @classmethod
    def from_text(cls, text):
        hour_text, minute_text = text.split(":")
        hour, minute = int(hour_text), int(minute_text)
        if not cls.is_valid(hour, minute):
            raise ValueError("invalid time")
        return cls(hour, minute)

    def display(self):
        return f"{self.hour:02d}:{self.minute:02d}"


text = input()
try:
    clock = ClockTime.from_text(text)
    print(clock.display())
except ValueError:
    print("invalid")
