def flatten_record(record):
    flat = {}

    def walk(value, path):
        if isinstance(value, (dict, list)) and value:
            items = value.items() if isinstance(value, dict) else enumerate(value)
            for key, inner in items:
                walk(inner, f"{path}.{key}" if path else str(key))
        else:
            flat[path] = value

    for key, value in record.items():
        walk(value, str(key))
    return flat
