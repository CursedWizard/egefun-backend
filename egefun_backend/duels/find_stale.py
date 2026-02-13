from datetime import datetime, timedelta
import logging
from channels.db import database_sync_to_async
from duels.models import DuelInstance, RoundInfo
from duels.DuelManager import DuelManager
from tasks.types import RoundStatusType
from .controllers import delete, filter, select_related, to_list, update_object
from django.utils import timezone

ROUND_LIVE_TIME = timedelta(hours=24)
DUEL_LIVE_TIME = timedelta(days=9)

@database_sync_to_async
def get_stale_rounds(**kwargs):
    stale_rounds = RoundInfo.objects.filter(
        status=RoundStatusType.IN_PROGRESS,
        updated_at__lt=datetime.today() - ROUND_LIVE_TIME,
        **kwargs
    )
    stale_duels = DuelInstance.objects.filter(
        created_at__lt=datetime.today() - DUEL_LIVE_TIME,
        **kwargs)
    return stale_rounds

async def nullify_stale_rounds(**kwargs):
    stale_rounds = await to_list(await filter(
        await select_related(RoundInfo.objects, "user", "duel",
            "opponent_round", "opponent_round__user"),
        status=RoundStatusType.IN_PROGRESS,
        updated_at__lt=timezone.now() - ROUND_LIVE_TIME,
        **kwargs))

    for round in stale_rounds:
        if round.opponent_round is None:
            print(f"{round.pk} has corrupted opponent_round...")
            continue

        if round.user is None or round.opponent_round.user is None:
            continue

        duel_manager = await DuelManager.init_by_duel(round.user.vk_id, round.duel.pk)
        await update_object(round, skipped=True)
        try:
            await duel_manager.nullify_next_round()
        except Exception as e:
            logging.error(f"Failed to nullify round {round.pk}")
            logging.error(e)


async def delete_stale_duels(**kwargs):
    stale_duels = await to_list(await filter(DuelInstance.objects,
        created_at__lt=timezone.now() - DUEL_LIVE_TIME,
        **kwargs))

    for duel in stale_duels:
        logging.info(f"Deleting duel {duel.pk}...")
        await delete(duel)

