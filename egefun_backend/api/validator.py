import logging
from typing import Tuple
from django.core.exceptions import MultipleObjectsReturned, ObjectDoesNotExist
from duels.models import DuelInstance
from users.models import User
from channels.db import database_sync_to_async

from utils.check_hash import make_token

def get_or_create_user(vk_id: str) -> Tuple[User, str]:
    try:
        user = User.objects.get(vk_id=vk_id)
        auth_code = user.auth_code
    except User.DoesNotExist:
        auth_code = make_token()
        user = User(vk_id=vk_id, auth_code=auth_code, hearts=3)

    return user, auth_code


@database_sync_to_async
def validate_user(user_vk_id: str, auth_code: str):
    try:
        user: User = User.objects.get(vk_id=user_vk_id)
    except (ObjectDoesNotExist, MultipleObjectsReturned):
        logging.debug("User not found")
        return None

    if not user.is_valid_user(user_vk_id, auth_code):
        logging.debug("User is not authorized")
        return None

    return user


@database_sync_to_async
def validate_duel(user: User, duel_id: int):
    try:
        duel: DuelInstance = DuelInstance.objects.get(id=duel_id)
    except (ObjectDoesNotExist, MultipleObjectsReturned):
        logging.debug("Duel not found")
        return None

    if not duel.user_in_instance(user):
        logging.debug("User's not authorized to access this duel")
        return None

    return duel



