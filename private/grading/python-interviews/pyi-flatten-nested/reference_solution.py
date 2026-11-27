import ast


def flatten(items):
    for item in items:
        if isinstance(item, list):
            yield from flatten(item)
        else:
            yield item


print(*flatten(ast.literal_eval(input())))
