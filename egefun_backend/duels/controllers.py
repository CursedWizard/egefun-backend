from channels.db import database_sync_to_async
from django.core.exceptions import MultipleObjectsReturned, ObjectDoesNotExist

from duels.models import DuelHistory, DuelInstance, RoundInfo, TaskInfo
from users.models import User


@database_sync_to_async
def order_by(set, *args):
    return set.order_by(*args)

@database_sync_to_async
def first(set):
    return set.first()

@database_sync_to_async
def filter(set, **kwargs):
    return set.filter(**kwargs)

@database_sync_to_async
def to_list(set):
    return list(set)

@database_sync_to_async
def update(set, **kwargs):
    return set.update(**kwargs)

@database_sync_to_async
def exists(set, **kwargs):
    return set.exists()

@database_sync_to_async
def select_related(set, *args):
    return set.select_related(*args)

@database_sync_to_async
def get(set, **kwargs):
    try:
        return set.get(**kwargs)
    except (ObjectDoesNotExist, MultipleObjectsReturned):
        return None

@database_sync_to_async
def create(cls, **kwargs):
    obj = cls(**kwargs)
    obj.save()
    return obj

@database_sync_to_async
def delete(obj):
    return obj.delete()

@database_sync_to_async
def update_object(object, **kwargs):
    for attr in kwargs.keys():
        if not hasattr(object, attr):
            raise ValueError
        else:
            setattr(object, attr, kwargs[attr])
    object.save()

@database_sync_to_async
def update_tasks(task: TaskInfo, **kwargs):
    TaskInfo.objects.filter(pk=task.pk).update(**kwargs)


@database_sync_to_async
def get_first_duel(**kwargs):
    return DuelInstance.objects.filter(**kwargs).first()

@database_sync_to_async
def filter_rounds(**kwargs):
    return RoundInfo.objects.filter(**kwargs)


@database_sync_to_async
def update_rounds(rounds, **kwargs):
    return rounds.update(kwargs)

@database_sync_to_async
def duelExists(id):
    return DuelInstance.objects.filter(id=id).exists()

@database_sync_to_async
def get_user(vk_id: str):
    return User.objects.get(vk_id=vk_id)

@database_sync_to_async
def async_get_duel(**kwargs):
    return DuelInstance.objects.filter(**kwargs).first()

@database_sync_to_async
def update_duel(duel, opponent):
    rounds = RoundInfo.objects.filter(duel=duel, user__isnull=True)
    for round in rounds:
        round.user = opponent
        round.save()

    duel.opponent_two = opponent
    duel.save()

@database_sync_to_async
def async_create_duel(**kwargs):
    duel_inst = DuelInstance(**kwargs)
    duel_inst.save()
    return duel_inst

@database_sync_to_async
def async_add_opponent_round(round, opponent_round):
    round.opponent_round = opponent_round
    round.save()

@database_sync_to_async
def async_create_round_info(**kwargs):
    round_user = RoundInfo(**kwargs)
    round_user.save()
    return round_user

@database_sync_to_async
def async_create_task_info(**kwargs):
    task_info = TaskInfo(**kwargs)
    task_info.save()
    return task_info

@database_sync_to_async
def async_get_values_list(model):
    return [val for val in model.values_list('pk', flat=True)]

@database_sync_to_async
def async_get_rounds(**kwargs):
    return RoundInfo.objects.filter(**kwargs)

@database_sync_to_async
def async_get_round(**kwargs):
    return RoundInfo.objects.filter(**kwargs).first()

@database_sync_to_async
def async_get_rounds_by_duel(duel):
    return ([val for val in RoundInfo.objects.filter(duel=duel, user=duel.opponent_one)],
            [val for val in RoundInfo.objects.filter(duel=duel, user=duel.opponent_two)])

@database_sync_to_async
def async_get_tasks_by_round(round):
    tasks = TaskInfo.objects.filter(round=round)
    return [val for val in tasks]

@database_sync_to_async
def async_get_task(**kwargs):
    return TaskInfo.objects.filter(**kwargs).first()

@database_sync_to_async
def async_update_task(task, **kwargs):
    task.update(**kwargs)

