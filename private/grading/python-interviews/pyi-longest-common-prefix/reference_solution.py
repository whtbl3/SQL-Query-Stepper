def common_prefix(words):
    prefix = []
    for column in zip(*words):
        if len(set(column)) != 1:
            break
        prefix.append(column[0])
    return ''.join(prefix)


print(common_prefix(input().split()))
