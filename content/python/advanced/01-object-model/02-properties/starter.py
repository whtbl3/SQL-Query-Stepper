class Order:
    _quantity = 2

    @property
    def quantity(self):
        return self._quantity

    @quantity.setter
    def quantity(self, value):
        pass  # TODO

order = Order()
try:
    order.quantity = int(input())
except ValueError:
    print("invalid")
print(order.quantity)
