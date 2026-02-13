from channels.db import database_sync_to_async
import strawberry

from api.types import ExtendedInfo
from api.validator import validate_duel
from users.models import User
from asgiref.sync import async_to_sync


@strawberry.type
class ForgetDuelType:
    message: str


@database_sync_to_async
def forget_duel(self, info: ExtendedInfo, duel_id: int) -> ForgetDuelType:
    user = info.context.get("user")

    duel = async_to_sync(validate_duel)(user, duel_id)
    if not duel:
        return ForgetDuelType(message="error")

    if duel.forget_duel(user):
        duel.delete()

    return ForgetDuelType(message="ok")
