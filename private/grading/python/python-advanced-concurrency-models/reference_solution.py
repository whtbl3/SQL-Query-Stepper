def choose_model(workload: str, api: str) -> str:
    if workload == "cpu":
        return "process"
    if api == "async":
        return "asyncio"
    return "thread"

workload = input().strip()
api = input().strip()
print(choose_model(workload, api))
