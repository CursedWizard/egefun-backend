import json
import random

import pytest
import logging

from api.schema import schema
from duels.DuelManager import DuelManager
from duels.TaskChecker import TaskChecker
from duels.consumers import DuelManagerConsumer
from duels.models import DuelStatus
from tasks.types import RoundStatusType, TaskStatusType
from utils.BaseTestDuelClass import BaseTest, USER_ONE_ID, USER_TWO_ID
from channels.routing import URLRouter
from channels.testing import WebsocketCommunicator
from utils import logger
from django.urls.conf import re_path

application = URLRouter([
    re_path(r'ws/duel/(?P<duel_id>\w+)/$', DuelManagerConsumer.as_asgi()), # type: ignore
])

class TestStartRound(BaseTest):
    @pytest.mark.asyncio
    async def test_start_round(self):
        duel = await DuelManager.init_by_opponents(USER_ONE_ID, "bot")
        await duel.create_duel()

        assert duel.current_duel != None

        options = '1, 3'

        user_task_checker: TaskChecker = await TaskChecker.create(
                duel.current_duel.pk,
                USER_ONE_ID)

        communicator = WebsocketCommunicator(
            application, f"ws/duel/{duel.current_duel.pk}/")
        connected, subprotocol = await communicator.connect()
        assert connected

        query_start = """
                mutation StartDuel($duelId: Int!) {
                  startRound(duelId: $duelId) {
                    started
                    tasks {
                      chooseTask {
                        options
                      }
                      commaTask {
                        commaText
                      }
                      description
                      secondsToAnswer
                    }
                  }
                }
            """

        ### FIRST ROUND ###
        await user_task_checker.check_answers(options, 10)

        round = await user_task_checker.__get_round_by_position__(0)
        task = await user_task_checker.__get_task_by_round_and_position__(round, 0)

        assert round.status == RoundStatusType.IN_PROGRESS
        assert task.status == TaskStatusType.IN_PROGRESS

        result = await schema.execute(
            query_start,
            context_value={"user_vk_id": "idRoot"},
            variable_values={"duelId": duel.current_duel.pk},
        )
        assert result.errors is None
        assert result.data

        assert result.data.get("startRound", None) != None
        logging.info(result.data.get("startRound"))

        query = """
                mutation CheckAnswers($chosenOptions: String!, $duelId: Int!, $timeSpent: Int!) {
                  checkAnswers(chosenOptions: $chosenOptions, duelId: $duelId, timeSpent: $timeSpent) {
                    message
                  }
                }
            """
        for i in range(4):
            result = await schema.execute(
                query,
                context_value={"user_vk_id": "idRoot"},
                variable_values={"duelId": duel.current_duel.pk, "chosenOptions": options,
                    "timeSpent": random.randint(2, 6)},
            )
            assert result.errors is None
            assert result.data

            response = await communicator.receive_from()
            received_data = json.loads(response)

            assert received_data['vk_id'] == 'idRoot'
            logging.info(f"{received_data['vk_id']} received score: {received_data['score']}")

        round = await user_task_checker.__get_round_by_position__(0)
        task = await user_task_checker.__get_task_by_round_and_position__(round, 0)
        assert task.status != TaskStatusType.IN_PROGRESS
        assert round.status == RoundStatusType.COMPLETED_UNDETERMINED

        round = await user_task_checker.__get_round_by_position__(1)
        assert round.status == RoundStatusType.NOT_STARTED

        # Second user joined the duel
        duel = await DuelManager.init_by_opponents(USER_ONE_ID, USER_TWO_ID)
        await duel.replace_bot_with_opponent()

        assert duel.current_duel != None

        opponent_task_checker: TaskChecker = await TaskChecker.create(
                duel.current_duel.pk,
                USER_TWO_ID)

        await opponent_task_checker.check_answers(options, 10)
        round = await opponent_task_checker.__get_round_by_position__(0)
        task = await opponent_task_checker.__get_task_by_round_and_position__(round, 0)

        assert round.status == RoundStatusType.IN_PROGRESS
        assert task.status == TaskStatusType.IN_PROGRESS

        result = await schema.execute(
            query_start,
            context_value={"user_vk_id": USER_TWO_ID},
            variable_values={"duelId": duel.current_duel.pk},
        )

        assert result.errors is None
        assert result.data

        for i in range(4):
            await opponent_task_checker.check_answers('1', 10)

        round = await opponent_task_checker.__get_round_by_position__(0)
        task = await opponent_task_checker.__get_task_by_round_and_position__(round, 0)
        assert task.status != TaskStatusType.IN_PROGRESS
        assert round.status == RoundStatusType.LOST

        duel = await DuelManager.init_by_duel(duel.current_duel.pk)
        assert duel.current_duel and duel.current_duel.status == DuelStatus.IN_PROGRESS


    def setUp(self) -> None:
        return super().setUp()

    def tearDown(self) -> None:
        return super().tearDown()


