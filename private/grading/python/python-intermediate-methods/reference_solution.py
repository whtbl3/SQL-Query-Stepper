class Order:
    def __init__(self, price):
        self.price = price

    def total(self, quantity):
        return self.price * quantity
print(Order(int(input())).total(int(input())))
