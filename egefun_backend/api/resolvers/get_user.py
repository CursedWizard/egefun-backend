from typing import Optional
import strawberry
from api.types import ExtendedInfo
from duels.controllers import get
from duels.rewards import get_next_exp_cap
from users.models import User
from users.schema.types import UserType


async def get_user(self, info: ExtendedInfo, vk_id: Optional[str]) -> Optional[UserType]:
    if vk_id:
        user: User = await get(vk_id=vk_id)
    else:
        user: User = info.context.get("user")  # type: ignore

    if user is None:
        return None

    return UserType(
        vk_id=user.vk_id,
        first_name=user.first_name,
        last_name=user.last_name,
        hearts=user.hearts,
        level=user.level,
        experience=user.experience,
        gems=user.gems,
        nextExpCap=get_next_exp_cap(user.level),
        photo_200=user.photo_200)
