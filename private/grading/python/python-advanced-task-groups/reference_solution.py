import asyncio
async def fetch(name):
    await asyncio.sleep(0)
    return name.lower()

async def main(names):
    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(fetch(name)) for name in names]
    for task in tasks:
        print(task.result())

asyncio.run(main(input().split()))
