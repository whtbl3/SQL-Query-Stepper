class Brightness:
    def __init__(self, level):
        self.level = level

    @property
    def level(self):
        return self._level

    @level.setter
    def level(self, new_level):
        self._level = new_level  # TODO: reject values outside 0..100


initial = int(input())
updated = int(input())
try:
    setting = Brightness(initial)
    setting.level = updated
    print(setting.level)
except ValueError:
    print("invalid")
