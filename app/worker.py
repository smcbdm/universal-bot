"""Worker entrypoint. External publishing is deliberately not wired until OAuth and policy gates are configured."""
import asyncio
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("universal_bot.worker")

async def run_worker():
    logger.info("Worker started in safe mode; no external write handlers are enabled.")
    while True:
        await asyncio.sleep(30)

if __name__ == "__main__":
    asyncio.run(run_worker())
