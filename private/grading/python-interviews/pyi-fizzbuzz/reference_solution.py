def fizzbuzz(n):
    lines = []
    for i in range(1, n + 1):
        word = 'Fizz' * (i % 3 == 0) + 'Buzz' * (i % 5 == 0)
        lines.append(word or str(i))
    return lines


n = int(input())
for line in fizzbuzz(n):
    print(line)
