scores = list(map(int, input().split()))
total = 0
for score in scores:
    if score == 0:
        break
    if score < 0:
        continue
    total += score
print(total)

