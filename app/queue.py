from redis.asyncio import Redis
from app.config import get_settings

STREAM = "universal-bot:jobs"
GROUP = "universal-bot-workers"

def redis_client() -> Redis:
    return Redis.from_url(get_settings().redis_url, decode_responses=True)

async def enqueue_job(job_id: int, job_type: str) -> str:
    client = redis_client()
    try:
        message_id = await client.xadd(STREAM, {"job_id": str(job_id), "job_type": job_type})
        return message_id
    finally:
        await client.aclose()

async def ensure_consumer_group(client: Redis) -> None:
    try:
        await client.xgroup_create(STREAM, GROUP, id="0", mkstream=True)
    except Exception as exc:
        if "BUSYGROUP" not in str(exc):
            raise
