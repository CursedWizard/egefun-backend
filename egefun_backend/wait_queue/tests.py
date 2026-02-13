import json

from channels.routing import URLRouter
from channels.testing import WebsocketCommunicator
from django.conf.urls import url
from django.test import TestCase
from django.urls import re_path

from utils import BaseTest, USER_ONE_ID, USER_TWO_ID
from wait_queue.consumers import KEY_NAME, QueueConsumer
from utils.queue import queue

application = URLRouter([
    url(r'^ws/wait_queue/(?P<room_id>\w+)/$', QueueConsumer.as_asgi()), # type: ignore
])

# Create your tests here.
class MyTests(BaseTest):
    async def test_get_bot(self):
        communicator = WebsocketCommunicator(application, f"ws/wait_queue/{USER_ONE_ID}/")
        connected, subprotocol = await communicator.connect()

        assert connected
        # Test sending text
        text_data = json.dumps({"message": "give me bot"}, indent=4)
        await communicator.send_to(text_data=text_data)
        response = await communicator.receive_from()
        received_data = json.loads(response)

        assert received_data[KEY_NAME] == "bot"
        # assert response == "hello"
        # Close
        await communicator.disconnect()
        queue.clear()

    async def test_get_pair_connections(self):
        user_one = USER_ONE_ID
        user_two = USER_TWO_ID
        communicator_one = WebsocketCommunicator(application, f"ws/wait_queue/{user_one}/")
        communicator_two = WebsocketCommunicator(application, f"ws/wait_queue/{user_two}/")

        connected_one, subprotocol = await communicator_one.connect()
        assert queue.top() == user_one

        connected_two, subprotocol = await communicator_two.connect()
        assert len(queue) == 0

        # First receives data
        response = await communicator_one.receive_from()
        received_data = json.loads(response)

        assert received_data.get(KEY_NAME, None) != None
        assert received_data[KEY_NAME] == user_two

        # Second receives data
        response = await communicator_two.receive_from()
        received_data = json.loads(response)

        assert received_data.get(KEY_NAME, None) != None
        assert received_data[KEY_NAME] == user_one

        # Close
        await communicator_one.disconnect()
        await communicator_two.disconnect()

    def setUp(self) -> None:
        return super().setUp()

    def tearDown(self) -> None:
        return super().tearDown()

