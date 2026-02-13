import logging
from duels.RoundWrapper import Round
from typing import List, Optional, Tuple, Union

from channels.db import database_sync_to_async
from duels.check_results import check_round_results, nullify_round
from duels.consumer_client import notify_user_check
from tasks.models import BaseTask, SubjectType, get_object_by_type

from duels.const import ROUNDS_PER_DUEL, TASKS_PER_ROUND
from duels.controllers import *
from duels.helpers import create_tasks_for_round, get_random_tasks
from duels.models import DuelInstance, DuelStatus, RoundInfo, TaskInfo, get_users_duel
from users.models import User
from tasks.types import RoundStatusType
from .duel_accounter import duel_accounter
from .rewards import calculate_rewards, add_rewards


class DuelManager():
    __duel__: DuelInstance

    # Initiator of the duel
    __user__: User

    # Opponent, might be bot
    __opponent__: Optional[User]

    def __init__(self) -> None:
        pass

    @classmethod
    async def init_by_duel(cls, user_vk_id: str, duel_id: int):
        self = DuelManager()
        self.__duel__ = await get(DuelInstance.objects, id=duel_id)
        self.__user__ = await get(User.objects, vk_id=user_vk_id)
        self.__opponent__ = await database_sync_to_async(self.__duel__.get_opponent)(self.__user__)
        return self

    @classmethod
    async def init_by_opponents(cls, user_vk_id: str, opponent_vk_id: Optional[str]):
        self = DuelManager()
        self.__user__ = await get_user(vk_id=user_vk_id)
        if opponent_vk_id != "bot" and opponent_vk_id != None:
            self.__opponent__ = await get_user(vk_id=opponent_vk_id)
        else:
            self.__opponent__ = None
        return self

    async def create_duel(self, subject: SubjectType, random=False):
        """
        Creates DuelInstance with corresponding rounds and tasks
        """
        self.__duel__ = await create(DuelInstance,
            opponent_one=self.__user__,
            opponent_two=self.__opponent__,
            subject=subject,
            is_random=random
            )

        for idx in range(ROUNDS_PER_DUEL):
            random_tasks = await get_random_tasks(subject)
            status = RoundStatusType.NOT_STARTED
            if idx == 0:
                status = RoundStatusType.IN_PROGRESS
                
            user_round = await create(RoundInfo,
                position_in_sequence=idx,
                duel=self.__duel__,
                status=status,
                user=self.__user__)

            await create_tasks_for_round(user_round, random_tasks)

            opponent_round = await create(RoundInfo,
                position_in_sequence=idx,
                duel=self.__duel__,
                opponent_round=user_round,
                status=status,
                user=self.__opponent__)

            await update_object(user_round, opponent_round=opponent_round)

            await create_tasks_for_round(opponent_round, random_tasks)

        return self.__duel__

    async def has_duel_with_bot(self, subject: SubjectType) -> Optional[DuelInstance]:
        return await first(await filter(DuelInstance.objects, 
            opponent_one=self.__user__, subject=subject, opponent_two__isnull=True))

    async def replace_bot_with_opponent(self, subject: SubjectType) -> Optional[DuelInstance]:
        """
        If __user__ has duels with bot (__opponent__ is None)
        update __duel__ to one of the found ones
        """
        duel_inst = await self.has_duel_with_bot(subject)

        # No duel with bot found
        if duel_inst is None:
            return None
        else:
            self.__duel__ = duel_inst

        # IMPORTANT: Updating duel's opponent before updating round's opponent
        await update_object(duel_inst, opponent_two=self.__opponent__)

        await update(await filter(RoundInfo.objects,
            duel=duel_inst, user__isnull=True),
            user=self.__opponent__)

        return duel_inst


    async def get_next_duel(self, subject: SubjectType):
        return await database_sync_to_async(get_users_duel)(
            self.__user__,
            self.__opponent__,
            status=DuelStatus.IN_PROGRESS,
            subject=subject)


    async def are_opponents_friends(self):
        if self.__opponent__ is None:
            return False
        return await database_sync_to_async(self.__duel__.are_opponents_friends)()


    async def user_has_duel_with_bot(self):
        return exists(await filter(DuelInstance.objects,
            opponent_one=self.__user__, opponent_two__isnull=True))


    async def nullify_next_round(self):
        """
        Sets status of the NEXT round to WRONG and
        checks round results
        """
        round = await Round.get_next_round(self.__user__, self.__duel__)
        if not round:
            logging.debug("No NEXT(IN_PROGRESS) round found")
            return
        else:
            logging.debug(f"Nullifying round ({round.get_instance().pk}")
        await nullify_round(round)


    async def nullify_started_round(self):
        """
        Sets status of the STARTED round to WRONG and
        checks round results
        """
        round = await Round.get_started_round(self.__user__, self.__duel__)
        if round is None:
            logging.debug("No STARTED round found")
            return
        else:
            logging.debug(f"Nullifying round ({round.get_instance().pk}")
        await nullify_round(round)


    async def start_next_round(self):
        """
        Sets next round status to started
        """
        logging.debug(duel_accounter.get_duel(self.__user__.vk_id))
        logging.debug(str(self.__duel__.pk))
        if duel_accounter.get_duel(self.__user__.vk_id) != str(self.__duel__.pk):
            logging.debug("Has active session already")
            return None

        round = await Round.get_next_round(self.__user__, self.__duel__)
        if round == None:
            logging.debug("No IN_PROGRESS round found")
            return None
        await update_object(round.__round__, status=RoundStatusType.STARTED)

        return round


    async def check_next_task(self, chosen_options: str, time_spent: int):
        """
        Checks answers for the next IN_PROGRESS task and notifies
        the user about the results through websocket
        """
        round = await Round.get_started_round(self.__user__, self.__duel__)
        if round == None:
            logging.debug("No IN_PROGRESS round found")
            return

        task = await round.get_next_task()
        if task == None:
            logging.debug("No IN_PROGRESS task found")
            return

        task_obj: BaseTask = await get_object_by_type(task.task_type, task.task_id)
        answers, status, progress = await database_sync_to_async(task_obj.check_answers)(chosen_options)

        divisor = 4 if await self.are_opponents_friends() else 1
        score, exp, gems = calculate_rewards(
            progress, time_spent, task_obj.seconds_to_answer, divisor)

        await add_rewards(self.__user__, gems=gems, experience=exp)
        await notify_user_check(self.__duel__.pk, self.__user__.vk_id,
                          round.__current_idx__, task.position_in_sequence, task.status,
                          score, exp, gems, chosen_options, answers
                          )
        await update_object(task, status=status, chosen_options=chosen_options, score=score)

        if task.position_in_sequence == TASKS_PER_ROUND - 1:
            await database_sync_to_async(check_round_results)(round)

