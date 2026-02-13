import random
from duels.controllers import exists, filter, async_get_values_list
from duels.models import TaskInfo
from tasks.models import BaseTask, SubjectType, task_class_by_type
from duels.const import TASKS_PER_ROUND
from tasks.models import TaskType
from typing import List, Tuple, Union
from channels.db import database_sync_to_async

from utils.random_toss import true_with_probability

TaskInfoType = Tuple[int, TaskType]

@database_sync_to_async
def create_tasks_for_round(round, tasks: List[TaskInfoType]):
    TaskInfo.objects.bulk_create([
        TaskInfo(
            position_in_sequence=idx,
            round=round,
            task_type=tasks[idx][1],
            task_id=tasks[idx][0]) for idx in range(len(tasks))
    ])


async def get_available_task_types_by_subject(subject: SubjectType) -> List[int]:
    """
    Return a list of TaskTypes
    """
    result = []
    for idx, task in enumerate(task_class_by_type):
        if await exists(await filter(task.objects, subject=subject)):
            result.append(idx)

    return result


def get_task_sample_list(task_by_chance: dict[TaskType, List[int]]):
    task_list = [TaskType.CHOOSE]
    sample_amount_list = [4]

    for task in task_by_chance.keys():
        amount = 0

        for chance in task_by_chance[task]:
            if true_with_probability(chance):
                amount += 1

        if amount == 0:
            continue

        task_list += [task]
        sample_amount_list[0] -= amount
        sample_amount_list += [amount]

    return (task_list, sample_amount_list)


async def get_sample_amount(subject: SubjectType) -> Tuple[List[TaskType], List[int]]:
    """
    Generates a tuple of lists of task types and amounts of the
    sample respectively
    """

    if subject == SubjectType.RUS:
        taskByChance = {
            TaskType.COMMA: [96],
            TaskType.BINARY: [96]
        }
        return get_task_sample_list(taskByChance)
    elif subject == SubjectType.HISTORY:
        taskByChance = {
            TaskType.BINARY: [100, 90]
        }
        return get_task_sample_list(taskByChance)


async def get_random_pks_with_types(k: int, type: TaskType, subject: SubjectType) -> List[TaskInfoType]:
    if k == 0:
        return []

    task_class = await filter(task_class_by_type[type].objects, subject=subject)

    # Creates list with pks of tasks of specified type
    pks = await async_get_values_list(task_class)
    random_pk: List[int] = random.sample(pks, k=k)
    
    return [(pk, type) for pk in random_pk]


async def get_random_tasks(subject: SubjectType):
    """
    Returns a list with randomly formed tuples of (task.idx, task.type)
    """
    result: List[TaskInfoType] = []
    task_types, sample_amount = await get_sample_amount(subject)

    for idx, number in enumerate(sample_amount):
        task = await get_random_pks_with_types(number, task_types[idx], subject) # type: ignore
        result += task
        
    random.shuffle(result)

    return result

