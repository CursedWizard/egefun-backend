import logging
from typing import Any, List, NamedTuple, Optional
from api.types import ExtendedInfo
from duels.controllers import get_user
from .types import CheckAnswersType
from duels.DuelManager import DuelManager
from api.validator import validate_duel
from users.models import User
from utils import unbase64

class ResolveCheckAnswersInfo(NamedTuple):
    duel_id: int
    chosen_options: str
    time_spent: int

def decode_answer_data(answes: str) -> Optional[ResolveCheckAnswersInfo]:
    decoded_data = unbase64(answes)
    if ":" not in decoded_data:
        return None
    parsed_data = decoded_data.split(":")

    if len(parsed_data) != 3:
        return None

    try:
        duel_id = int(parsed_data[0])
        chosen_options = parsed_data[1]
        time_spent = int(parsed_data[2])
    except ValueError:
        return None

    return ResolveCheckAnswersInfo(duel_id, chosen_options, time_spent)

async def check_answers(self, info: ExtendedInfo, answers_data: str):
    decoded_answers = decode_answer_data(answers_data)
    user: User = info.context.get("user") #type: ignore

    if not decoded_answers:
        return CheckAnswersType(message="Corrupted data")
    else:
        duel_id, chosen_options, time_spent = decoded_answers

    duel = await validate_duel(user, duel_id)
    if not duel:
        return CheckAnswersType(message="Not authorized")

    duel_manager: DuelManager = await DuelManager.init_by_duel(user.vk_id, duel_id)
    await duel_manager.check_next_task(chosen_options, time_spent)

    return CheckAnswersType(message="ok")
