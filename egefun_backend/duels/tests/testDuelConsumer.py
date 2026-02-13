import json
import logging

from django.urls import re_path, path
import random

from duels.DuelManager import DuelManager
from duels.consumers import DuelManagerConsumer
from duels.adapter import encode_duel_ws_data
from duels.RoundWrapper import Round
from tasks.models import SubjectType
from utils.BaseTestDuelClass import USER_ONE_ID, USER_TWO_ID
from utils import BaseTest
from channels.routing import URLRouter
from channels.testing import WebsocketCommunicator

application = URLRouter([
    path('ws/duel/<duel_id>/', DuelManagerConsumer.as_asgi()), # type: ignore
])

PRINT_RESULTS = False

class TestDuelConsumer(BaseTest):

    async def test_duel(self):
        duel_manager = await DuelManager.init_by_opponents(USER_ONE_ID, "bot")
        await duel_manager.create_duel(SubjectType.HISTORY)
        assert duel_manager.__duel__ != None

        options = '1'
        auth_code = "123"

        encoded_data = encode_duel_ws_data(
            duel_manager.__duel__.pk, USER_ONE_ID, auth_code)

        communicator = WebsocketCommunicator(
            application, f"ws/duel/{encoded_data}/")
        connected, subprotocol = await communicator.connect()
        assert connected

        await duel_manager.start_next_round()

        ### FIRST ROUND ###
        for i in range(4):
            await duel_manager.check_next_task(options, random.randint(2, 8))

            response = await communicator.receive_from()
            received_data = json.loads(response)

            assert received_data['vk_id'] == 'idRoot'
            logging.info(f"{received_data['vk_id']} received score: {received_data['score']}")


        duel_manager = await DuelManager.init_by_opponents(USER_ONE_ID, USER_TWO_ID)
        duel = await duel_manager.replace_bot_with_opponent()

        assert duel

        duel_manager = await DuelManager.init_by_duel(USER_TWO_ID, duel.pk)

        encoded_data = encode_duel_ws_data(
            duel_manager.__duel__.pk, USER_TWO_ID, auth_code)
        communicator_two = WebsocketCommunicator(
            application, f"ws/duel/{encoded_data}/")
        connected, subprotocol = await communicator_two.connect()
        assert connected

        await duel_manager.start_next_round()

        for i in range(4):
            await duel_manager.check_next_task(options, random.randint(2, 8))

            response = await communicator.receive_from()
            await communicator_two.receive_from()
            received_data = json.loads(response)

            assert received_data['vk_id'] == 'idTester'
            logging.info(f"{received_data}")


        await communicator.disconnect()


    def setUp(self) -> None:
        return super().setUp()

    def tearDown(self) -> None:
        return super().tearDown()
