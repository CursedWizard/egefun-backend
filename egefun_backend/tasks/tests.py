from typing import Any
from django.test import TestCase

from tasks.types import TaskStatusType
from .methods import general_check_answers
from .models import CommaTask, ChooseTask, StringOption, SubjectType, BinaryAnswer, BinaryTask

description = "Птицы (1) выбирая себе (2) спутников жизни (3) придают большое значение оттенкам оперения. И если у пернатого кавалера нет (4) присущей (5) его собратьям шапочки, то шансы получить благосклонность от невесты невелики."

# Create your tests here.
class CheckAnswersTestCase(TestCase):

    def setUp(self):
        # put data into database
        self.option_1 = StringOption.objects.create(option="эмал..вый")
        self.option_2 = StringOption.objects.create(option="бессонн..ца")
        self.option_3 = StringOption.objects.create(option="податл..вый")
        self.option_4 = StringOption.objects.create(option="удоста..ваться")
        self.option_5 = StringOption.objects.create(option="виновн..к")

        self.choose_task = ChooseTask.objects.create(
            description="Выберите слово, в котором на месте пропуска пишется буква Е.",
            seconds_to_answer=10,
        )

        self.choose_task.options.add(
            self.option_1,
            self.option_2,
            self.option_3,
            self.option_4,
            self.option_5)
        self.choose_task.answers.add(self.option_1)

        self.comma_task = CommaTask.objects.create(
            description="Расставьте запятые в предложениях.",
            seconds_to_answer=10,
            comma_text=description,
            answers="1, 3")

        self.true_false_task = BinaryTask.objects.create(
            description="Расставьте запятые в предложениях.",
            seconds_to_answer=10,
            subject=SubjectType.RUS,
            answer=BinaryAnswer.TRUE)

    def tearDown(self):
        self.option_1.delete()
        self.option_2.delete()
        self.option_3.delete()
        self.option_4.delete()
        self.option_5.delete()
        self.choose_task.delete()
        self.comma_task.delete()
        self.true_false_task.delete()

    def test_comma_task_correct(self):
        chosen_options = '1, 3'
        output = self.comma_task.check_answers(chosen_options)

        self.assertEqual(output, ("1, 3", TaskStatusType.CORRECT, 100))

    def test_choose_task_wrong(self):
        chosen_options = "эмалый"
        output = self.choose_task.check_answers(chosen_options)

        self.assertEqual(output, (self.option_1.option, TaskStatusType.WRONG, 0))

    def test_true_false_task(self):
        chosen_options = f"{BinaryAnswer.FALSE}"
        output = self.true_false_task.check_answers(chosen_options)

        self.assertEqual(output, (f"{BinaryAnswer.TRUE}", TaskStatusType.WRONG, 0))

        chosen_options = f"{BinaryAnswer.TRUE}"
        output = self.true_false_task.check_answers(chosen_options)

        self.assertEqual(output, (f"{BinaryAnswer.TRUE}", TaskStatusType.CORRECT, 100))

