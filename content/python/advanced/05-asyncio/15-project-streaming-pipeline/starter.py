import asyncio
import sys
from itertools import batched

async def transform(code):
    await asyncio.sleep(0)
    return code.lower()

async def process(lines):
    pass  # TODO

asyncio.run(process(sys.stdin))
