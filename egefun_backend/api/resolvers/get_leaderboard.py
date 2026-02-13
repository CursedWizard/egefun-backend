
from typing import Optional
from django.core.exceptions import MultipleObjectsReturned, ObjectDoesNotExist
import strawberry

from api.types import ExtendedInfo
from channels.db import database_sync_to_async

from users.models import User
from leaderboard.leaderboard import Leaderboard, leaderboard_gems, leaderboard_exp

@strawberry.type
class LeaderboardUserType:
    vk_id: str
    first_name: str
    last_name: str
    hearts: int
    level: int
    experience: float
    gems: float
    total_experience: float
    photo_200: str

@strawberry.type
class GetLeaderboardType:
    by_gems: list[LeaderboardUserType]
    by_experience: list[LeaderboardUserType]

def get_list_by_leaderboard(leaderboard: Leaderboard):
    user_list = []
    user_vk_ids = leaderboard.get_user_range(50)

    for vk_id in user_vk_ids:
        try:
            u = User.objects.get(vk_id=vk_id)
            user_list.append(u)
        except (ObjectDoesNotExist, MultipleObjectsReturned):
            continue

    return user_list

@database_sync_to_async
def get_leaderboard(self, info: ExtendedInfo) -> Optional[GetLeaderboardType]:
    return GetLeaderboardType(by_gems=get_list_by_leaderboard(leaderboard_gems),
            by_experience=get_list_by_leaderboard(leaderboard_exp))

