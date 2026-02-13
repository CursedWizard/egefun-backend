import logging

from typing import Any, List
from duels.models import DuelHistory, DuelInstance, DuelStatus, RoundInfo, TaskInfo
from django.db.models import Sum
from duels.const import ROUNDS_PER_DUEL, TASKS_PER_ROUND
from duels.RoundWrapper import Round
from duels.consumer_client import notify_user_nullify
from duels.rewards import add_rewards
from tasks.types import RoundStatusType, TaskStatusType
from asgiref.sync import async_to_sync, sync_to_async
from duels.duel_history import update_user_winrate
from channels.db import database_sync_to_async

WINNING_DUEL_REWARD_GEMS = 10
DRAW_DUEL_REWARD_GEMS = WINNING_DUEL_REWARD_GEMS / 2

FRIENDS_MATCH_DIVISOR = 5

def get_total_score_by_round(round: RoundInfo):
    tasks_score = TaskInfo.objects.filter(round=round).aggregate(Sum('score'))
    return tasks_score["score__sum"]


async def nullify_round(round: Round):
    user = round.get_instance().user
    duel = round.get_instance().duel

    await round.nullify_tasks()
    await notify_user_nullify(duel.id, user.vk_id)

    await database_sync_to_async(check_round_results)(round)


def check_round_results(round: Round):
    started_round = round.get_instance()

    if started_round is None:
        logging.error("No active round found for the duel")
        return

    opponent_round = started_round.opponent_round

    user_score = get_total_score_by_round(started_round)
    started_round.total_score = user_score

    # If opponent still doing tasks or hasn't started round yet
    if opponent_round is None or \
            opponent_round.status == RoundStatusType.IN_PROGRESS or \
            opponent_round.status == RoundStatusType.STARTED:
        started_round.status = RoundStatusType.COMPLETED_UNDETERMINED
        started_round.save()
        return

    opponent_score = opponent_round.total_score

    if user_score == opponent_score:
        started_round.status = RoundStatusType.DRAW
        opponent_round.status = RoundStatusType.DRAW
    elif user_score > opponent_score:
        started_round.status = RoundStatusType.WON
        opponent_round.status = RoundStatusType.LOST
    else:
        started_round.status = RoundStatusType.LOST
        opponent_round.status = RoundStatusType.WON

    RoundInfo.objects.bulk_update([started_round, opponent_round], [
                                  "status", "total_score"])

    if started_round.position_in_sequence == ROUNDS_PER_DUEL - 1:
        check_duel_results(started_round.duel)
    else:
        next_round = async_to_sync(round.next)()
        if next_round is not None:
            next_round = next_round.get_instance()
            next_round.status = RoundStatusType.IN_PROGRESS
            next_round.opponent_round.status = RoundStatusType.IN_PROGRESS
            next_round.save()
            next_round.opponent_round.save()


def check_duel_results(duel: DuelInstance):
    if duel is None:
        print("Duel is undefined")
        return

    opponent_one_round_wons = RoundInfo.objects.filter(
        user=duel.opponent_one,
        status=RoundStatusType.WON,
        duel=duel
    ).count()
    opponent_two_round_wons = RoundInfo.objects.filter(
        user=duel.opponent_two,
        status=RoundStatusType.WON,
        duel=duel
    ).count()

    winning_reward = WINNING_DUEL_REWARD_GEMS
    draw_reward = DRAW_DUEL_REWARD_GEMS

    if duel.are_opponents_friends():
        winning_reward = winning_reward / FRIENDS_MATCH_DIVISOR
        draw_reward = draw_reward / FRIENDS_MATCH_DIVISOR

    if opponent_one_round_wons > opponent_two_round_wons:
        duel.status = DuelStatus.OPPONENT_ONE_WON
        update_user_winrate(duel.opponent_one, duel.opponent_two, 1)
        async_to_sync(add_rewards)(duel.opponent_one, winning_reward, 0)
    elif opponent_one_round_wons < opponent_two_round_wons:
        duel.status = DuelStatus.OPPONENT_TWO_WON
        update_user_winrate(duel.opponent_two, duel.opponent_one, 1)
        async_to_sync(add_rewards)(duel.opponent_two, winning_reward, 0)
    else:
        duel.status = DuelStatus.DRAW
        async_to_sync(add_rewards)(duel.opponent_one, draw_reward, 0)
        async_to_sync(add_rewards)(duel.opponent_two, draw_reward, 0)

    duel.save()
