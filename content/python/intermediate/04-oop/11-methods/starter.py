class Order:
    def __init__(self, price):
        self.price = price

    def total(self, quantity):
        pass  # TODO
print(Order(int(input())).total(int(input())))
