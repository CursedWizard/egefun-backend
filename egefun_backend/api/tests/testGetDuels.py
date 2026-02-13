from api.schema import schema
from duels.DuelManager import DuelManager
from duels.TaskChecker import TaskChecker
from utils.BaseTestDuelClass import USER_ONE_ID, USER_TWO_ID, BaseTest
import pytest

from django.test import TestCase, TransactionTestCase

from duels.DuelManager import DuelManager
from duels.TaskChecker import TaskChecker
from duels.controllers import async_get_rounds_by_duel
from duels.models import DuelStatus
from tasks.types import RoundStatusType, TaskStatusType
from tasks.models import ChooseTask, CommaTask, StringOption
from users.models import User
import logging

class TestGetDuels(BaseTest):
    @pytest.mark.asyncio
    async def test_get_duels_with_bot(self):
        duel = await DuelManager.init_by_opponents(USER_ONE_ID, "bot")
        await duel.create_duel()

        assert duel.current_duel != None

        options = '1, 3'

        user_task_checker: TaskChecker = await TaskChecker.create(
                duel.current_duel.pk,
                USER_ONE_ID)

        ### FIRST ROUND ###

        await user_task_checker.check_answers(options, 10)
        await user_task_checker.check_answers(options, 10)
        await user_task_checker.check_answers(options, 10)
        await user_task_checker.check_answers(options, 10)

        query = """
                query MyQuery {
                  getDuels {
                    opponentTurn {
                      duelId
                      opponent {
                        vkId
                      }
                    }
                    yourTurn {
                      duelId
                      opponent {
                        vkId
                      }
                    }
                  }
                }
            """
        result = await schema.execute(
            query,
            context_value={"user_vk_id": "idRoot"}
        )
        assert result.errors is None
        assert result.data
        # assert len(result.data.get("opponentTurn", [])) != 0
        logging.info("Duel with bot")
        logging.info(result.data.get("getDuels", {}))

    @pytest.mark.asyncio
    async def test_get_duels(self):
        duel = await DuelManager.init_by_opponents(USER_ONE_ID, USER_TWO_ID)
        await duel.create_duel()

        assert duel.current_duel != None

        options = '1, 3'

        user_task_checker: TaskChecker = await TaskChecker.create(
                duel.current_duel.pk,
                USER_ONE_ID)

        ### FIRST ROUND ###

        await user_task_checker.check_answers(options, 10)
        await user_task_checker.check_answers(options, 10)
        await user_task_checker.check_answers(options, 10)
        await user_task_checker.check_answers(options, 10)

        await duel.create_duel()

        user_task_checker: TaskChecker = await TaskChecker.create(
                duel.current_duel.pk,
                USER_ONE_ID)

        ### FIRST ROUND ###

        await user_task_checker.check_answers(options, 10)
        await user_task_checker.check_answers(options, 10)
        await user_task_checker.check_answers(options, 10)
        await user_task_checker.check_answers(options, 10)

        query = """
                query MyQuery {
                  getDuels {
                    opponentTurn {
                      duelId
                    }
                    yourTurn {
                      duelId
                    }
                  }
                }
            """
        result = await schema.execute(
            query,
            context_value={"user_vk_id": "idRoot"}
        )
        assert result.errors is None
        assert result.data
        # assert len(result.data.get("opponentTurn", [])) != 0
        assert result.data.get("getDuels", {}) != {}

    def setUp(self) -> None:
        return super().setUp()

    def tearDown(self) -> None:
        return super().tearDown()
