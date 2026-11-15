class Flags:
    def __init__(self):
        object.__setattr__(self, "_flags", {})

    def __getattribute__(self, name):
        if name == "count":
            flags = object.__getattribute__(self, "_flags")
            return len(flags)
        if name.startswith("flag_"):
            flags = object.__getattribute__(self, "_flags")
            if name in flags:
                return flags[name]
            raise AttributeError(name)
        return object.__getattribute__(self, name)

    def __getattr__(self, name):
        if name.startswith("flag_"):
            return "unset"
        raise AttributeError(name)

    def __setattr__(self, name, value):
        if name.startswith("flag_"):
            flags = object.__getattribute__(self, "_flags")
            flags[name] = value
            return
        object.__setattr__(self, name, value)


flags = Flags()
for _ in range(int(input())):
    parts = input().split()
    if parts[0] == "SET":
        setattr(flags, parts[1], parts[2])
    elif parts[0] == "GET":
        print(getattr(flags, parts[1]))
    else:
        print(flags.count)
