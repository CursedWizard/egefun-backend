from typing import List, Optional, Tuple
from django.db.models.query import QuerySet
from django.db.models.query_utils import Q
import strawberry
from api.types import ExtendedInfo
from duels.models import DuelHistory, DuelInstance, DuelStatus, RoundInfo
from duels.const import ROUNDS_PER_DUEL
from tasks.types import RoundStatusType
from channels.db import database_sync_to_async
from .types import (
    DuelsType,
    ExtendedDuelType
)

def get_active_round(duel, user) -> RoundInfo:
    if RoundInfo.objects.filter(
            duel=duel,
            user=user,
            status=RoundStatusType.COMPLETED_UNDETERMINED
    ).exists():
        return RoundInfo.objects.filter(
            duel=duel,
            user=user,
            status=RoundStatusType.COMPLETED_UNDETERMINED
        ).first()  # type: ignore

    active_round = RoundInfo.objects.filter(
            Q(duel=duel) &
            Q(user=user) &
            Q(Q(status=RoundStatusType.IN_PROGRESS) |
            Q(status=RoundStatusType.STARTED))
            ).order_by(
                    "position_in_sequence").first()

    # Implying that round doesn't have
    # round in progress so we return the
    # last one as default
    if active_round == None:
        return RoundInfo.objects.filter(
            duel=duel,
            user=user,
            ).order_by("position_in_sequence").last() # type: ignore
    # if active_round:
    #     active_round = active_round.position_in_sequence
    # else:
    #     active_round = ROUNDS_PER_DUEL - 1

    return active_round


def get_round_stats(duel, user) -> Tuple[int, int]:
    wins = RoundInfo.objects.filter(
        duel=duel, user=user, status=RoundStatusType.WON).count()
    defeats = RoundInfo.objects.filter(
        duel=duel, user=user, status=RoundStatusType.LOST).count()
    return (wins, defeats)


def get_duel(round: RoundInfo) -> ExtendedDuelType:
    duel: DuelInstance = round.duel
    user = round.user
    opponent = round.opponent_round.user
    wins, defeats = get_round_stats(duel, user)
    active_round = get_active_round(duel, user)

    return ExtendedDuelType(
        duel_id=duel.pk,
        user=user,
        opponent=opponent,
        round_wins=wins,
        round_defeats=defeats,
        active_round=active_round.position_in_sequence,
        status=duel.get_status_for_user(user),
        active_opponent_round_status=active_round.opponent_round.status,
        subject=duel.subject,
        are_friends=duel.are_opponents_friends()
    )


def get_turn_duels(rounds: QuerySet[RoundInfo]):
    turn_duels = []

    for round in rounds:
        if round.duel.is_duel_forgotten(round.user):
            continue
        turn_duels.append(get_duel(round))

    return turn_duels


@database_sync_to_async
def get_duels(info: ExtendedInfo) -> DuelsType:
    user = info.context.get("user")

    all_rounds_user_turn = RoundInfo.objects.select_related('duel').filter(
        status=RoundStatusType.IN_PROGRESS,
        user=user)

    your_turn_duels = get_turn_duels(all_rounds_user_turn)

    all_rounds_opponent_turn = RoundInfo.objects.select_related('duel').filter(
        Q(opponent_round__status=RoundStatusType.IN_PROGRESS) |
        Q(opponent_round__status=RoundStatusType.STARTED),
        user=user)

    opponent_turn_duels = get_turn_duels(all_rounds_opponent_turn)

    rounds_with_finished_duels = RoundInfo.objects.select_related('duel').filter(
        user=user, position_in_sequence=2).exclude(
                duel__status=DuelStatus.IN_PROGRESS)

    finished_duels = get_turn_duels(rounds_with_finished_duels)


    return DuelsType(
        your_turn=your_turn_duels,
        opponent_turn=opponent_turn_duels,
        finished_duels=finished_duels
    )
