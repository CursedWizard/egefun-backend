import json
import random

import pytest

from api.schema import schema
from duels.DuelManager import DuelManager
from duels.TaskChecker import TaskChecker
from duels.consumers import DuelManagerConsumer
from utils.BaseTestDuelClass import BaseTest, USER_ONE_ID, USER_TWO_ID
from channels.routing import URLRouter
from channels.testing import WebsocketCommunicator
from utils import logger
from django.urls.conf import re_path

_g = "mimic_duel"

logger.add_to_group(_g)

application = URLRouter([
    re_path(r'ws/duel/(?P<duel_id>\w+)/$', DuelManagerConsumer.as_asgi()), # type: ignore
])

class TestMimicDuel(BaseTest):
    @pytest.mark.asyncio
    async def test_mimic_duel(self):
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

        query = """
                mutation CheckAnswers($chosenOptions: String!, $duelId: Int!, $timeSpent: Int!) {
                  checkAnswers(chosenOptions: $chosenOptions, duelId: $duelId, timeSpent: $timeSpent) {
                    message
                  }
                }
            """

        ### FIRST ROUND ###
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
            logger.info(f"{received_data['vk_id']} received score: {received_data['score']}", _g)

    def setUp(self) -> None:
        return super().setUp()

    def tearDown(self) -> None:
        return super().tearDown()


