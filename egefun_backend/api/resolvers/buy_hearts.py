from typing import Literal

import strawberry

from api.types import ExtendedInfo
from duels.controllers import update_object
from duels.rewards import add_rewards
from users.models import User
from leaderboard.leaderboard import leaderboard_gems, leaderboard_exp


HeartType = Literal["simple", "semibig", "big"]

hearts_by_type = {
    # name      hearts  gems(cost)
    "simple":   (2,     50),
    "semibig":  (5,     120),
    "big":      (8,     180)
}

@strawberry.type
class BuyHeartsType:
    result: bool
    message: str

async def buy_hearts(self, info: ExtendedInfo, type: str) -> BuyHeartsType:
    user: User = info.context.get("user") #type: ignore
    if hearts_by_type.get(type, None) is None:
        return BuyHeartsType(result=False, message="Error in input data")

    product = hearts_by_type[type]
    if user.gems < product[1]:
        return BuyHeartsType(result=False, message="Not enough gems")

    await add_rewards(user, -product[1], 0, product[0])

    return BuyHeartsType(result=True, message="ok")
