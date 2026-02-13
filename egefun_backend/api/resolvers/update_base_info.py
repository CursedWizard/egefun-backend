import logging
from typing import Optional
import strawberry
from api.types import ExtendedInfo
from duels.controllers import update_object
from egefun.settings import APP_ID, VK_SECRET
from users.models import User
from utils.check_hash import check_friend_valid, check_hash_valid
from channels.db import database_sync_to_async

@strawberry.type
class UpdateBaseInfoType:
    message: str

@strawberry.input
class BaseInfoInputType:
    time: int
    sign: str
    friend_hash: Optional[str]

@database_sync_to_async
def add_friend(user: User, friend: User):
    user.friends.add(friend)

async def update_base_info(self, info: ExtendedInfo,
        input: BaseInfoInputType) -> UpdateBaseInfoType:
    user: User = info.context.get("user")  # type: ignore

    if not check_hash_valid(user.vk_id, APP_ID, input.time, input.sign, VK_SECRET):
        return UpdateBaseInfoType(message="Sign is invalid")

    time_diff = input.time - user.last_time_visited_app
    if time_diff > 0 and time_diff < 360:
        await update_object(user, last_time_visited_app=input.time)

        if input.friend_hash:
            friend = await check_friend_valid(input.friend_hash)
            if friend is not None and friend.vk_id != user.vk_id:
                await add_friend(user, friend)

        return UpdateBaseInfoType(message="ok")

    logging.debug("time_diff is not ok")
    return UpdateBaseInfoType(message="Suspicious request")

