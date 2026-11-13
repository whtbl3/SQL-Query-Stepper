import asyncio
async def fetch(name):
    await asyncio.sleep(0)
    return f"ready {name}"

async def main(name):
    pass  # TODO

asyncio.run(main(input()))
