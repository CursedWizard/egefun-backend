from typing import Optional
import strawberry

from api.types import ExtendedInfo
from channels.db import database_sync_to_async

from users.models import User


@strawberry.type
class CanStartDuelType:
    result: bool
    message: str


@database_sync_to_async
def can_start_duel(self, info: ExtendedInfo) -> Optional[CanStartDuelType]:
    user: User = info.context.get("user") #type: ignore
    result = False
    message = "not eligible"

    if user.is_eligible_to_start_duel():
        result = True
        message = "ok"

    return CanStartDuelType(result=result, message=message)
