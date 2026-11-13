scores = list(map(int, input().split()))
new_score = int(input())
scores.append(new_score)
print(scores[0], scores[-1])

