class Plain:
    def render(self, amount):
        return str(amount)
class Labeled:
    def render(self, amount):
        return f"Total: {amount}"
class Report:
    def __init__(self, formatter):
        self.formatter = formatter
    def render(self, amount):
        return self.formatter.render(amount)
kind = input()
print(Report(Plain() if kind == "plain" else Labeled()).render(int(input())))
