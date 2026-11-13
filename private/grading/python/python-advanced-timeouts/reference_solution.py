import asyncio
async def work(mode):
    try:
        if mode == "wait":
            await asyncio.Event().wait()
        return "done"
    finally:
        print("closed")

async def main(mode):
    try:
        async with asyncio.timeout(0):
            result = await work(mode)
        print(result)
    except TimeoutError:
        print("timeout")

asyncio.run(main(input()))
