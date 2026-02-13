import json

import pytest

from api.schema import schema
from duels.DuelManager import DuelManager
from duels.TaskChecker import TaskChecker
from utils.BaseTestDuelClass import BaseTest, USER_ONE_ID, USER_TWO_ID

class TestGetDuelInfo(BaseTest):
    @pytest.mark.asyncio
    async def test_get_tasks(self):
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

        duel = await DuelManager.init_by_opponents(USER_ONE_ID, USER_TWO_ID)
        await duel.replace_bot_with_opponent()

        assert duel.current_duel != None

        opponent_task_checker: TaskChecker = await TaskChecker.create(
                duel.current_duel.pk,
                USER_TWO_ID)

        await opponent_task_checker.check_answers('1', 10)
        await opponent_task_checker.check_answers('1', 10)
        await opponent_task_checker.check_answers('1', 10)
        await opponent_task_checker.check_answers('1', 10)

        query = """
                query GetTasks($duelId: Int!) {
                  getTasks(duelId: $duelId) {
                    description
                    secondsToAnswer
                    commaTask {
                      commaText
                    }
                    chooseTask {
                      options
                    }
                  }
                }
            """
        result = await schema.execute(
            query,
            context_value={"user_vk_id": "idRoot"},
            variable_values={"duelId": duel.current_duel.pk},
        )

        assert result.errors is None
        assert result.data

        assert result.data.get("getTasks", {}) != {}

    def setUp(self) -> None:
        return super().setUp()

    def tearDown(self) -> None:
        return super().tearDown()



