import logging
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

from users.models import User


channel_layer = get_channel_layer()


async def notify_user_nullify(duel_id: int, vk_id: str):
    if not channel_layer:
        logging.error("Channel layer is None")
        return

    await channel_layer.group_send(
        f"{duel_id}", {
            "type": "notify_all_in_group",
            "vk_id": vk_id,
            "mode": "nullify"
        })

async def notify_user_connected(duel_id: int, user: User):
    if not channel_layer:
        logging.error("Channel layer is None")
        return

    await channel_layer.group_send(
        f"{duel_id}", {
            "type": "notify_all_in_group",
            "vk_id": user.vk_id,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "photo_200": user.photo_200,
            "level": user.level,
            "mode": "connected"
        })


async def notify_user_check(duel_id: int, vk_id: str, round_idx: int, task_idx: int,
                            task_status: int, score: float, exp: float,
                            gems: float, chosen_options: str, answers: str):
    if not channel_layer:
        logging.error("Channel layer is None")
        return

    await channel_layer.group_send(
        f"{duel_id}", {
            "type": "notify_all_in_group",
                    "vk_id": vk_id,
                    "round": round_idx,
                    "task": task_idx,
                    "task_status": task_status,
                    "score": score,
                    "exp_earned": exp,
                    "gems_earned": gems,
                    "chosen_options": chosen_options,
                    "answers": answers,
                    "mode": "check_answer"
        })

