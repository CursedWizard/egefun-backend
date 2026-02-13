from celery import shared_task
from duels.find_stale import delete_stale_duels, nullify_stale_rounds
from asgiref.sync import async_to_sync

@shared_task
def test():
    print('Does it work?')

@shared_task
def check_rounds():
    async_to_sync(nullify_stale_rounds)()

@shared_task
def check_duels():
    async_to_sync(delete_stale_duels)()
