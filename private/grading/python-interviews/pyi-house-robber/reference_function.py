def rob(money):
    skip = take = 0
    for m in money:
        skip, take = max(skip, take), skip + m
    return max(skip, take)
