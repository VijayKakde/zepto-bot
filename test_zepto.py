import asyncio
import sys

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from zepto import run_zepto_automation

async def test():
    items = [{"name": "amul ice cream", "quantity": "3"}]
    result = await run_zepto_automation(items)
    print(result)

asyncio.run(test())