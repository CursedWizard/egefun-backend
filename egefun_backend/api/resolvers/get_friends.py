import strawberry
from typing import List
from api.types import ExtendedInfo
from duels.controllers import to_list, filter
from duels.models import get_users_history
from users.models import User
from channels.db import database_sync_to_async

@strawberry.type
class FriendListType:
    vk_id: str
    first_name: str
    last_name: str
    total_games: int
    photo: str

async def get_friends(self, info: ExtendedInfo) -> List[FriendListType]:
    user: User = info.context.get("user")  # type: ignore
    friends = []
    friends_list = await to_list(await filter(user.friends))

    for friend in friends_list:
        total_games = 0
        users_history = await database_sync_to_async(get_users_history)(user, friend)

        if users_history is not None:
            total_games = users_history.wins + \
                    users_history.defeats + users_history.draws

        friends.append(FriendListType(
            vk_id=friend.vk_id,
            first_name=friend.first_name,
            last_name=friend.last_name,
            photo=friend.photo_200,
            total_games=total_games)
        )

    return friends
