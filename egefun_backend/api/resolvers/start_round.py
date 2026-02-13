from channels.db import database_sync_to_async

from api.types import ExtendedInfo
from duels.DuelManager import DuelManager
from duels.models import DuelInstance, RoundInfo, TaskInfo
from api.validator import validate_duel
from users.models import User
from tasks.models import TaskType, BinaryTask, task_class_by_type
from api.resolvers.types import (
    BaseTaskType,
    ChooseTaskType,
    CommaTaskType,
    StartRoundType,
    BinaryTaskType,
)

unpack_method_by_type = {
    TaskType.COMMA: lambda task_info: CommaTaskType(
        comma_text=task_info.comma_text,
        content=task_info.content),
    TaskType.CHOOSE: lambda task_info: ChooseTaskType(
        options=[
            option.option for option in task_info.options.all()],
        number_of_options=task_info.number_of_options),
    TaskType.BINARY: lambda task_info: BinaryTaskType(
        additional_text=task_info.additional_text
    )
}

@database_sync_to_async
def get_task_list(round):
    tasks = TaskInfo.objects.filter(
            round=round).order_by("position_in_sequence")

    tasks_list = []
    for task in tasks:
        task_info = task_class_by_type[task.task_type].objects.get(
            id=task.task_id)

        temp_task = [None for i in range(len(unpack_method_by_type))]
        temp_task[task.task_type] = unpack_method_by_type[task.task_type](task_info)

        tasks_list.append(BaseTaskType(
            description=task_info.description,
            seconds_to_answer=task_info.seconds_to_answer,
            comma_task=temp_task[TaskType.COMMA],
            choose_task=temp_task[TaskType.CHOOSE],
            binary_task=temp_task[TaskType.BINARY],
        ))

    return tasks_list

async def start_round(self, info: ExtendedInfo, duel_id: int) -> StartRoundType:
    user: User = info.context.get("user") #type: ignore
    duel: DuelInstance = await validate_duel(user, duel_id)

    if duel == None:
        return StartRoundType(started=False, tasks=None)

    duel_manager = await DuelManager.init_by_duel(user.vk_id, duel_id)
    round = await duel_manager.start_next_round()

    if round is None:
        return StartRoundType(started=False, tasks=None)
    else:
        task_list = await get_task_list(round.__round__)
        return StartRoundType(started=True, tasks=task_list)

