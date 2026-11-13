scores = list(map(int, input().split()))
new_score = int(input())
trial = scores.copy()
trial.append(new_score)
print(scores)
print(trial)

