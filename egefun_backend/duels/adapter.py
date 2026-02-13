import asyncio
import logging
from typing import Any, Literal, NamedTuple, Optional
from channels.db import database_sync_to_async
from django.core.exceptions import ObjectDoesNotExist

from duels.models import DuelInstance
from api.validator import validate_duel, validate_user
from utils import base64
from users.models import User
from utils.base64 import unbase64
from asgiref.sync import async_to_sync
from .duel_accounter import duel_accounter


class ResolveDuelWsInfo(NamedTuple):
    user: User
    duel: DuelInstance

def encode_duel_ws_data(duel_id: int, vk_id: str, auth_code: str):
    return base64(f"{duel_id}:{vk_id}:{auth_code}")


async def decode_duel_ws_data(data: str) -> Optional[ResolveDuelWsInfo]:
    decoded_data = unbase64(data)
    if ":" not in decoded_data:
        return None

    parsed_data = decoded_data.split(":")
    if len(parsed_data) != 3:
        return None

    try:
        duel_id = parsed_data[0]
        user_id = parsed_data[1]
        auth_code = parsed_data[2]
    except ValueError:
        return None

    user: Optional[User] = await validate_user(user_id, auth_code)
    if not user:
        return None
    duel: Optional[DuelInstance] = await validate_duel(user, duel_id)

    if not duel:
        return None

    if duel_accounter.is_tracked(user.vk_id):
        logging.debug("User already have ongoing connection")
        return None
    else:
        duel_accounter.track_user(user.vk_id, duel.pk)

    return ResolveDuelWsInfo(user, duel)

