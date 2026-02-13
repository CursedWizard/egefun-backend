from django.test import TestCase, TransactionTestCase

from tasks.models import ChooseTask, CommaTask, StringOption, SubjectType, BinaryAnswer, BinaryTask
from users.models import User

USER_ONE_ID = "idRoot"
USER_TWO_ID = "idTester"

class BaseTest(TransactionTestCase):
    option_list = []
    choose_task_list = []
    comma_task_list = []
    true_false_list = []
    user_list = []

    def create_true_false_task(self, subject: SubjectType):
        task = BinaryTask.objects.create(
            description="Расставьте запятые в предложениях.",
            seconds_to_answer=10,
            subject=subject,
            answer=BinaryAnswer.TRUE)
        self.true_false_list.append(task)

    def create_choose_task(self, subject: SubjectType):
        option_1 = StringOption.objects.create(option="эмал..вый")
        option_2 = StringOption.objects.create(option="бессонн..ца")
        option_3 = StringOption.objects.create(option="податл..вый")
        option_4 = StringOption.objects.create(option="удоста..ваться")
        option_5 = StringOption.objects.create(option="виновн..к")
        self.option_list.extend([option_1, option_2, option_3, option_4, option_5])

        choose_task = ChooseTask.objects.create(
            description="Выберите слово, в котором на месте пропуска пишется буква Е.",
            seconds_to_answer=10,
            subject=subject
        )

        self.choose_task_list.append(choose_task)

        choose_task.options.add(
            option_1,
            option_2,
            option_3,
            option_4,
            option_5)

        choose_task.answers.add(option_1)

    def create_comma_task(self, subject: SubjectType):
        description = "Птицы (1) выбирая себе (2) спутников жизни (3) придают большое значение оттенкам оперения. И если у пернатого кавалера нет (4) присущей (5) его собратьям шапочки, то шансы получить благосклонность от невесты невелики."
        comma_task = CommaTask.objects.create(
            description="Расставьте запятые в предложениях.",
            seconds_to_answer=10,
            comma_text=description,
            subject=subject,
            answers="1, 3")

        self.comma_task_list.append(comma_task)


    def clean_list(self, list):
        for obj in list:
            if obj.id != None:
                obj.delete()


    def tearDown(self) -> None:
        self.clean_list(self.option_list)
        self.clean_list(self.choose_task_list)
        self.clean_list(self.comma_task_list)
        self.clean_list(self.user_list)
        self.clean_list(self.true_false_list)
        return super().tearDown()


    def setUp(self) -> None:
        user_one = User.objects.create(
            auth_code="123",
            vk_id=USER_ONE_ID,
            first_name="Nikita",
            last_name="Smirnov")
        user_two = User.objects.create(auth_code="123", vk_id=USER_TWO_ID, first_name="Artem",
                            last_name="Kishkevich")

        self.user_list.extend([user_one, user_two])
        number_tasks = 10
        for i in range(number_tasks):
            self.create_comma_task(SubjectType.RUS)
            self.create_choose_task(SubjectType.RUS)
            self.create_choose_task(SubjectType.HISTORY)
            self.create_true_false_task(SubjectType.HISTORY)

        return super().setUp()
