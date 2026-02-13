from django.test import TestCase, TransactionTestCase
import functools
from duels.helpers import get_random_tasks, get_sample_amount, TASKS_PER_ROUND
from tasks.models import task_class_by_type
from utils import BaseTest


# Create your tests here.
class TestDuelHelpers(TestCase):
    async def test_get_range_number(self):
        numbers = await get_sample_amount()

        assert len(numbers) == len(task_class_by_type)
        assert functools.reduce(lambda a, b: a + b, numbers) == TASKS_PER_ROUND

        numbers = await get_sample_amount()

        assert len(numbers) == len(task_class_by_type)
        assert functools.reduce(lambda a, b: a + b, numbers) == TASKS_PER_ROUND

        task_class_by_type.pop()


class TestDuelCreationLogic(BaseTest):
    async def test_get_random_tasks(self):
        random_tasks = await get_random_tasks()
        table_by_type = {}
        problem = False

        for task in random_tasks:
            if table_by_type.get(task[1], None) == None:
                table_by_type[task[1]] = {task[0]: True}
            else:
                if table_by_type[task[1]].get(task[0], None) != None:
                    problem = True
                    break
                else:
                    table_by_type[task[1]][task[0]] = True

        if problem == True:
            print("Tasks are not unique!")
        assert problem == False



    def tearDown(self) -> None:
        return super().tearDown()


    def setUp(self) -> None:
        return super().setUp()
