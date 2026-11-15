class Brightness:
    def __init__(self, level):
        self.level = level

    @property
    def level(self):
        return self._level

    @level.setter
    def level(self, new_level):
        if not 0 <= new_level <= 100:
            raise ValueError("level must be between 0 and 100")
        self._level = new_level


initial = int(input())
updated = int(input())
try:
    setting = Brightness(initial)
    setting.level = updated
    print(setting.level)
except ValueError:
    print("invalid")
