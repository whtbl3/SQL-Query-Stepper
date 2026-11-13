import csv
import sys
for row in csv.DictReader(sys.stdin):
    if row.get("item"):
        print(row["item"])

