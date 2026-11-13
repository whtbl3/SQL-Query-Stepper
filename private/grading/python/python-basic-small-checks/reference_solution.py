def total_price(prices):
    total = 0
    for price in prices:
        total += price
    return total

print(total_price(list(map(int, input().split()))))
