import asyncio
import sys
from itertools import batched

async def transform(code):
    await asyncio.sleep(0)
    return code.lower()

async def process(lines):
    cleaned = (line.strip() for line in lines)
    for batch in batched((code for code in cleaned if code), 2):
        async with asyncio.TaskGroup() as group:
            tasks = [group.create_task(transform(code)) for code in batch]
        for task in tasks:
            print(task.result())

asyncio.run(process(sys.stdin))
