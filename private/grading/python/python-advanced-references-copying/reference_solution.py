teams = [list(map(int, input().split())), list(map(int, input().split()))]
new_score = int(input())
trial = [team.copy() for team in teams]
trial[0].append(new_score)
print(teams)
print(trial)

