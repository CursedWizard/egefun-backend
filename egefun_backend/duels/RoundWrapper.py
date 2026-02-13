from __future__ import annotations
import logging
from typing import Optional
from django.core.exceptions import MultipleObjectsReturned, ObjectDoesNotExist

from duels.models import DuelInstance, RoundInfo, TaskInfo
from duels.const import ROUNDS_PER_DUEL
from duels.controllers import *
from tasks.types import RoundStatusType, TaskStatusType
from users.models import User


class Round:
    __round__: RoundInfo
    __current_idx__: int

    def get_instance(self):
        return self.__round__

    def __init__(self, round: RoundInfo) -> None:
        self.__round__ = round
        self.__current_idx__ = self.__round__.position_in_sequence

    @classmethod
    async def get_started_round(cls, user: User, duel: DuelInstance) -> Optional[Round]:
        return await cls.__get_round__(user, duel, status=RoundStatusType.STARTED)

    @classmethod
    async def get_next_round(cls, user: User, duel: DuelInstance) -> Optional[Round]:
        return await cls.__get_round__(user, duel, status=RoundStatusType.IN_PROGRESS)

    async def get_next_task(self) -> Optional[TaskInfo]:
        """
        Get next TaskInfo object with IN_PROGRESS status
        """
        task = await first(await order_by(await filter(TaskInfo.objects, round=self.__round__,
            status=TaskStatusType.IN_PROGRESS), "position_in_sequence"))
        if task is None:
            logging.error("No active task found for the duel")
            return None
        else:
            return task

    async def get_tasks(self):
        """
        Return all tasks of the round
        """
        return await filter(TaskInfo.objects, round=self.__round__)

    async def nullify_tasks(self):
        """
        Sets status of all tasks to WRONG
        """
        await update(await filter(TaskInfo.objects,
            round=self.__round__,
            status=TaskStatusType.IN_PROGRESS), 
            status=TaskStatusType.WRONG,
            score=0
        )


    async def next(self):
        """
        Get Round instance with RoundInfo next to the current
        """
        if self.__current_idx__ == ROUNDS_PER_DUEL - 1:
            return None
        else:
            next_idx = self.__current_idx__ + 1
            next_round = await Round.__get_round__(
                self.__round__.user,
                self.__round__.duel,
                position_in_sequence=next_idx)
            return next_round

    async def prev(self):
        """
        Get Round instance with RoundInfo previous to the current
        """
        if self.__current_idx__ == 0:
            return None
        else:
            next_idx = self.__current_idx__ - 1
            next_round = await Round.__get_round__(
                self.__round__.user,
                self.__round__.duel,
                position_in_sequence=next_idx)
            return next_round

    @classmethod
    async def __get_round__(cls, user: User, duel: DuelInstance, **kwargs):
        """
        General class method to initialize RoundWrapper class,
        that wrap RoundInfo object
        """
        round_obj = None
        try:
            round_obj = await get(await select_related(RoundInfo.objects, "user", "duel"),
                                  duel=duel,
                                  user=user,
                                  **kwargs)
        except (ObjectDoesNotExist, MultipleObjectsReturned):
            pass

        if round_obj is None:
            return None
        else:
            return cls(round_obj)

