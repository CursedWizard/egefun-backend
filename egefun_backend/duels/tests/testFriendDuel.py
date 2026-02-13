from asgiref.sync import sync_to_async
from django.test import TestCase, TransactionTestCase
from duels.DuelManager import DuelManager
from duels.controllers import get
from users.models import User
from utils.BaseTestDuelClass import USER_ONE_ID, USER_TWO_ID, BaseTest
from channels.db import database_sync_to_async
from utils import base64


class TestFriendsDuel(BaseTest):
    async def test_friends_duel(self):
        user = await get(User.objects, vk_id=USER_ONE_ID)
        opponent = await get(User.objects, vk_id=USER_TWO_ID)

        assert not await database_sync_to_async(user.is_friend)(opponent)
        await database_sync_to_async(user.add_friend)(opponent)

        assert await database_sync_to_async(user.is_friend)(opponent)
        assert await database_sync_to_async(opponent.is_friend)(user)

        duel_manager = await DuelManager.init_by_opponents(USER_ONE_ID, USER_TWO_ID)

        duel = await duel_manager.get_next_duel()

        assert duel is None
        if duel is None:
            duel = await duel_manager.create_duel()

        assert await duel_manager.get_next_duel()

    def setUp(self) -> None:
        return super().setUp()

    def tearDown(self) -> None:
        return super().tearDown()


