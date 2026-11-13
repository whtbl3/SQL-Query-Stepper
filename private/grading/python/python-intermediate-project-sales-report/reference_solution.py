import csv
import json
import sys
def summarize(source):
    total = invalid = 0
    reader = csv.DictReader(source)
    if reader.fieldnames is None or "price" not in reader.fieldnames:
        raise ValueError("CSV requires a price column")
    for row in reader:
        try:
            price = int(row["price"])
            if price < 0:
                raise ValueError("negative price")
        except (TypeError, ValueError):
            invalid += 1
        else:
            total += price
    return {"total": total, "invalid": invalid}
print(json.dumps(summarize(sys.stdin), sort_keys=True))
