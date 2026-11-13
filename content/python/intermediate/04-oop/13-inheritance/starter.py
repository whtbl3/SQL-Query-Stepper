class Order:
    def total(self, price, quantity):
        return price * quantity
class FeeOrder(Order):
    def total(self, price, quantity):
        pass  # TODO
print(FeeOrder().total(int(input()), int(input())))
