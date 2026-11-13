def summarize(prices):
    subtotal = sum(prices)
    due = subtotal
    if subtotal >= 100:
        due -= 10
    return len(prices), subtotal, due

for number in summarize(list(map(int, input().split()))):
    print(number)
