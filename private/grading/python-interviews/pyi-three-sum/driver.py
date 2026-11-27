nums = list(map(int, input().split()))
triples = sorted(three_sum(nums))
for triple in triples:
    print(*triple)
if not triples:
    print('none')
