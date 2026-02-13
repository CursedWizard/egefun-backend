import strawberry
from api.types import ExtendedInfo
from duels.controllers import update_object
from users.models import User

@strawberry.type
class MutationResultType:
    result: bool
    message: str

async def add_to_favourite_reward(self, info: ExtendedInfo) -> MutationResultType:
    user: User = info.context.get("user")  # type: ignore

    if user.add_to_favourite_rewarded is False:
        await update_object(user, add_to_favourite_rewarded=True, hearts=user.hearts+2)
        return MutationResultType(result=True, message="Rewarded")

    return MutationResultType(result=False, message="Already received reward")

