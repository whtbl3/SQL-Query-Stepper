import asyncio
async def work(mode):
    try:
        if mode == "wait":
            await asyncio.Event().wait()
        return "done"
    finally:
        print("closed")

async def main(mode):
    pass  # TODO

asyncio.run(main(input()))
