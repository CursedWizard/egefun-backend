from abc import abstractmethod
from typing import List, Tuple
from django.contrib import admin
from django.contrib.admin import options
from django.db import models
from django.db.models.expressions import F
from django.db.models.query import QuerySet
from channels.db import database_sync_to_async
from tasks.types import TaskStatusType
from django.db.models import Count
from django.db.models.functions import Length, NullIf

from .methods import general_check_answers


class StringOption(models.Model):
    id = models.BigAutoField(primary_key=True)
    option = models.CharField(max_length=200, unique=True, db_collation="utf8_bin")

    def __str__(self):
        return self.option


class SubjectType(models.IntegerChoices):
    RUS = 0
    HISTORY = 1

# Create your models here.


class BaseTask(models.Model):
    id = models.BigAutoField(primary_key=True)
    description = models.TextField()
    seconds_to_answer = models.IntegerField(default=10)
    subject = models.IntegerField(
        choices=SubjectType.choices,
        default=SubjectType.HISTORY)

    @abstractmethod
    def check_answers(
            self, chosen_options: str) -> Tuple[str, TaskStatusType, int]:
        pass

    def __str__(self):
        if len(self.description) < 20:
            return self.description
        else:
            return self.description[:20] + "..."

    class Meta:
        abstract = True


class CommaTask(BaseTask):
    comma_text = models.TextField()
    answers = models.CharField(max_length=200)

    # Might be different characters (not only comma, двойные нн, for example)
    content = models.CharField(max_length=20, default=",")

    def check_answers(self, chosen_options: str):
        answer_list = [option.strip() for option in self.answers.split(",")]
        options_list = [option.strip() for option in chosen_options.split(",")]

        status, progress = general_check_answers(options_list, answer_list)
        return self.answers, status, progress


class ChooseTask(BaseTask):
    options = models.ManyToManyField(StringOption,
                                     related_name="+")
    answers = models.ManyToManyField(StringOption,
                                     related_name="+")

    # How many optioins can be selected for the task
    number_of_options = models.IntegerField(default=1)

    @admin.display(ordering=Length('description'), description='Description text length')
    def text_len(self):
        return len(self.description)

    @admin.display(ordering=NullIf(F('answers'), None), description='Answer number')
    def answer_number(self):
        return self.answers.count()

    def check_answers(self, chosen_options: str):
        answer: StringOption = self.answers.first()

        status: TaskStatusType = TaskStatusType.CORRECT
        if answer.option.strip() != chosen_options.strip():
            status = TaskStatusType.WRONG

        if status == TaskStatusType.CORRECT:
            return answer.option, status, 100
        else:
            return answer.option, status, 0


class BinaryAnswer(models.IntegerChoices):
    FALSE = 0
    TRUE = 1


class BinaryTask(BaseTask):
    answer = models.IntegerField(choices=BinaryAnswer.choices)
    additional_text = models.TextField(blank=True, null=True)

    def check_answers(self, chosen_options: str):
        status = TaskStatusType.WRONG
        progress = 0

        try:
            chosen_answer = int(chosen_options)
        except ValueError:
            return f"{self.answer}", status, progress

        if chosen_answer == self.answer:
            status = TaskStatusType.CORRECT
            progress = 100

        return f"{self.answer}", status, progress


class TaskType(models.IntegerChoices):
    COMMA = 0
    CHOOSE = 1
    BINARY = 2


task_class_by_type: List[BaseTask] = [
    CommaTask,
    ChooseTask,
    BinaryTask
]  # type: ignore


@database_sync_to_async
def get_object_by_type(status: TaskStatusType, task_id: int):
    return task_class_by_type[status].objects.get(id=task_id)
