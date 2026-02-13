
from django.db import models

class TaskStatusType(models.IntegerChoices):
    CORRECT = 0
    PART_CORRECT = 1
    WRONG = 2
    IN_PROGRESS = 3

class RoundStatusType(models.IntegerChoices):
    WON = 0
    LOST = 1
    DRAW = 2
    # next round to start
    # NEXT
    IN_PROGRESS = 3
    COMPLETED_UNDETERMINED = 4
    NOT_STARTED = 5
    STARTED = 6
