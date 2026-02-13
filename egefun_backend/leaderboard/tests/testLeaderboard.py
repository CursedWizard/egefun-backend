import random
from django.test import TestCase, TransactionTestCase
from utils.BaseTestDuelClass import BaseTest
from users.models import User

from leaderboard.leaderboard import leaderboard

class TestLeaderboard(BaseTest):
    def test_leaderboard(self):
        print("Testing")

        leaderboard.clear()

        for i in range(100):
            leaderboard.update_user(f"idTester{i}", random.randint(1, 1000))

        result_users = []
        users = leaderboard.get_user_range(70)
        # users = User.objects.in_bulk(users, field_name="vk_id")

        for user in users:
            cur = User.objects.get(vk_id=user)
            result_users.append(cur)

        # users = User.objects.in_bulk(users, field_name="vk_id")
        print(result_users)

        print(leaderboard.get_user_position("idRoot"))


    def setUp(self) -> None:

        for i in range(100):
            user = User.objects.create(
                auth_code="123",
                vk_id=f"idTester{i}",
                first_name="Nikita",
                last_name="Smirnov")
            self.user_list.append(user)

        return super().setUp()


    def tearDown(self) -> None:
        leaderboard.clear()
        return super().tearDown()
