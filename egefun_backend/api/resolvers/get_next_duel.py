import logging
from typing import Optional

from django.core.exceptions import MultipleObjectsReturned, ObjectDoesNotExist
import strawberry
from api.types import ExtendedInfo
from api.resolvers import get_duel_info
from duels.DuelManager import DuelManager
from api.resolvers.types import DuelInfoType
from api.validator import validate_user
from duels.controllers import get
from tasks.models import SubjectType
from users.models import User
from channels.db import database_sync_to_async

@strawberry.type
class GetNextDuelType:
    message: str
    duel_id: int

async def get_next_duel(self, info: ExtendedInfo, friend_vk_id: str, subject: int) -> Optional[GetNextDuelType]:
    user: User = info.context.get("user") #type: ignore
    friend: User = await get(User.objects, vk_id=friend_vk_id)

    if subject < 0 or subject > 1 or friend is None or not await database_sync_to_async(user.is_friend)(friend):
        logging.debug("Not a friend")
        return None

    duel_manager = await DuelManager.init_by_opponents(user.vk_id, friend_vk_id)
    duel = await duel_manager.get_next_duel(SubjectType(subject))

    if duel is None:
        logging.debug("Not active duel found. Creating...")
        duel = await duel_manager.create_duel(SubjectType(subject))

    return GetNextDuelType(message="ok", duel_id=duel.pk)
