def coin_change(coins, amount):
    fewest = [0] + [float('inf')] * amount
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a and fewest[a - c] + 1 < fewest[a]:
                fewest[a] = fewest[a - c] + 1
    return fewest[amount] if fewest[amount] != float('inf') else -1


coins = list(map(int, input().split()))
amount = int(input())
print(coin_change(coins, amount))
