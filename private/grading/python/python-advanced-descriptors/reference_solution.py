class NonNegative:
    def __set_name__(self, owner, name):
        self.storage_name = "_" + name

    def __get__(self, instance, owner):
        if instance is None:
            return self
        return instance.__dict__[self.storage_name]

    def __set__(self, instance, value):
        if value < 0:
            raise ValueError("points must be non-negative")
        instance.__dict__[self.storage_name] = value


class Score:
    points = NonNegative()

    def __init__(self, points):
        self.points = points


first = Score(int(input()))
second = Score(int(input()))
for score, value in ((first, int(input())), (second, int(input()))):
    try:
        score.points = value
    except ValueError:
        print("rejected")
print(first.points)
print(second.points)
