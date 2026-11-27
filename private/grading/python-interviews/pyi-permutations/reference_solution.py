def permutations(nums):
    nums = sorted(nums)
    out, path, used = [], [], [False] * len(nums)

    def grow():
        if len(path) == len(nums):
            out.append(path[:])
            return
        for i, x in enumerate(nums):
            if not used[i]:
                used[i] = True
                path.append(x)
                grow()
                path.pop()
                used[i] = False

    grow()
    return out


for p in permutations(list(map(int, input().split()))):
    print(*p)
