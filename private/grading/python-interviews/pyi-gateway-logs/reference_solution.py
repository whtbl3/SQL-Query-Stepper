from datetime import datetime


def summarize_logs(lines):
    hours, malformed = {}, 0
    for line in lines:
        parts = line.split("|")
        try:
            if len(parts) != 3:
                raise ValueError
            datetime.strptime(parts[0], "%Y-%m-%dT%H:%M:%SZ")
            status = int(parts[2])
            if not parts[2].isdigit() or not 100 <= status <= 599:
                raise ValueError
        except ValueError:
            malformed += 1
            continue
        bucket = hours.setdefault(parts[0][:13], {})
        kind = f"{status // 100}xx"
        bucket[kind] = bucket.get(kind, 0) + 1
    return {"hours": hours, "malformed": malformed}


args = __import__("json").loads(input())
result = summarize_logs(*args)
print(__import__("json").dumps(result, sort_keys=True))
