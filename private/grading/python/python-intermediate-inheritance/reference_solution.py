class Order:
    def total(self, price, quantity):
        return price * quantity
class FeeOrder(Order):
    def total(self, price, quantity):
        return super().total(price, quantity) + 3
print(FeeOrder().total(int(input()), int(input())))
