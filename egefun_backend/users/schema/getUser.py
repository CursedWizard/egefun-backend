from typing import TypeVar
from channels.db import database_sync_to_async
import strawberry
from strawberry.types.info import Info

from duels.models import DuelHistory, DuelInstance, RoundInfo, TaskInfo
from api.types import ExtendedInfo
from users.schema.types import UserType
from tasks.models import ChooseTask, CommaTask, task_class_by_type
from users.models import User
from duels.controllers import get_user

async def getUser(self, info: ExtendedInfo) -> UserType:
    return await get_user(vk_id=info.context.get("user_vk_id"))

