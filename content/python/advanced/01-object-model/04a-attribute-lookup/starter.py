class Flags:
    def __init__(self):
        object.__setattr__(self, "_flags", {})

    def __getattribute__(self, name):
        # TODO: Return the number of stored flags for "count".
        # For a stored flag, return its value. For a missing flag, raise AttributeError.
        return object.__getattribute__(self, name)

    def __getattr__(self, name):
        # TODO: Return "unset" for a missing flag_* name.
        raise AttributeError(name)

    def __setattr__(self, name, value):
        # TODO: Store flag_* values in _flags, not directly on the instance.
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
