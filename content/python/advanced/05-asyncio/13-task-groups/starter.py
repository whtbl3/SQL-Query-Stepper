import asyncio
async def fetch(name):
    await asyncio.sleep(0)
    return name.lower()

async def main(names):
    pass  # TODO

asyncio.run(main(input().split()))
