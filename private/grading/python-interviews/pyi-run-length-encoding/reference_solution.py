from itertools import groupby


def compress(text):
    return ''.join(f'{ch}{len(list(run))}' for ch, run in groupby(text))


print(compress(input().strip()))
