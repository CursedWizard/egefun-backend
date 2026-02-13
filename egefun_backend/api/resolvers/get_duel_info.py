from typing import Any, List, Optional
from channels.db import database_sync_to_async
from asgiref.sync import async_to_sync
import strawberry

from api.types import ExtendedInfo
from duels.models import DuelInstance, RoundInfo, TaskInfo
from duels.duel_history import get_duel_total_stats
from api.validator import validate_duel
from users.models import User
from .get_duels import get_duel
from .types import (
    RoundInfoType,
    DuelInfoType,
)

def form_rounds(rounds):
    user_rounds_list = []
    opponent_rounds_list = []
    for round in rounds:
        tasks = [val for val in TaskInfo.objects.filter(
            round=round).order_by("position_in_sequence")]
        user_round_info = RoundInfoType(
            tasks=tasks,
            total_score=round.total_score,
            status=round.status,
            updated_at=round.updated_at
        )
        opponent_tasks = [val for val in TaskInfo.objects.filter(
            round=round.opponent_round).order_by("position_in_sequence")]
        opponent_round_info = RoundInfoType(
            tasks=opponent_tasks,
            total_score=round.opponent_round.total_score,
            status=round.opponent_round.status,
            updated_at=round.updated_at
        )
        user_rounds_list.append(user_round_info)
        opponent_rounds_list.append(opponent_round_info)

    return user_rounds_list, opponent_rounds_list


@database_sync_to_async
def get_duel_info(self, info: ExtendedInfo, duel_id: int) -> Optional[DuelInfoType]:
    user = info.context.get("user")
    duel: Optional[DuelInstance] = async_to_sync(validate_duel)(user, duel_id)

    if duel == None:
        return None

    user_rounds = RoundInfo.objects.filter(
        duel=duel,
        user=user).order_by("position_in_sequence")

    user_rounds_list, opponent_rounds_list = form_rounds(user_rounds)
    # guranteed to be present
    duel_type = get_duel(user_rounds.first()) #type: ignore
    total_wins, total_defeats = get_duel_total_stats(user, duel)
    duel_status = duel.get_status_for_user(user)

    return DuelInfoType(
        duel_id=duel_type.duel_id,
        subject=duel_type.subject,
        user=duel_type.user,
        opponent=duel_type.opponent,
        round_wins=duel_type.round_wins,
        round_defeats=duel_type.round_defeats,
        active_round=duel_type.active_round,
        user_rounds=user_rounds_list,
        opponent_rounds=opponent_rounds_list,
        status=duel_status,
        total_wins=total_wins,
        total_defeats=total_defeats,
        are_friends=duel.are_opponents_friends()
    )
