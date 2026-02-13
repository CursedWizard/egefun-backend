import logging

from asgiref.sync import sync_to_async
import duels.find_stale as s


async def get_stale_rounds(self) -> str:
    await s.get_stale_rounds()
    return "ok"
