def merge_profiles(profiles):
    parent = list(range(len(profiles)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    owner = {}
    for i, profile in enumerate(profiles):
        for email in profile["emails"]:
            if email in owner:
                parent[find(i)] = find(owner[email])
            else:
                owner[email] = i
    groups = {}
    for i, profile in enumerate(profiles):
        group = groups.setdefault(find(i), {"id": profile["id"], "emails": set()})
        group["id"] = min(group["id"], profile["id"])
        group["emails"].update(profile["emails"])
    return sorted(
        ({"id": g["id"], "emails": sorted(g["emails"])} for g in groups.values()),
        key=lambda g: g["id"],
    )


args = __import__("json").loads(input())
result = merge_profiles(*args)
print(__import__("json").dumps(result, sort_keys=True))
