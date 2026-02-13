from django.db import models
from django.db.models.deletion import CASCADE
from tasks.models import SubjectType
from tasks.types import RoundStatusType, TaskStatusType
from tasks.models import TaskType
from users.models import User

# Create your models here.

def bot_or_name(user):
    if user == None:
        return "Bot"
    else:
        return user.first_name

class DuelHistory(models.Model):
    # Wins of opponent_one
    wins = models.IntegerField(default=0)
    # Defeats of opponent_two
    defeats = models.IntegerField(default=0)
    
    draws = models.IntegerField(default=0)

    opponent_one = models.ForeignKey(User, on_delete=CASCADE, related_name="+")
    opponent_two = models.ForeignKey(User, on_delete=CASCADE, related_name="+")

    def user_wins_defeats(self, user):
        if user.id == self.opponent_one.id:
            return (self.wins, self.defeats)
        else:
            return (self.defeats, self.wins)

    def __str__(self) -> str:
        return f"{self.opponent_one.first_name} vs {bot_or_name(self.opponent_two)}"

def get_users_history(user_one, user_two, **kwargs):
    duel = DuelHistory.objects.filter(
        opponent_one=user_one,
        opponent_two=user_two,
        **kwargs).first()

    if duel is not None:
        return duel

    return DuelHistory.objects.filter(
        opponent_one=user_two,
        opponent_two=user_one,
        **kwargs).first()


class DuelStatus(models.IntegerChoices):
    IN_PROGRESS = 0
    OPPONENT_ONE_WON = 1
    OPPONENT_TWO_WON = 2
    DRAW = 3

class DuelInstance(models.Model):
    opponent_one = models.ForeignKey(User, on_delete=CASCADE, related_name="+")
    opponent_two = models.ForeignKey(
        User, on_delete=CASCADE, related_name="+", blank=True, null=True)

    status = models.IntegerField(
        choices=DuelStatus.choices,
        default=DuelStatus.IN_PROGRESS)

    subject = models.IntegerField(choices=SubjectType.choices, default=SubjectType.RUS)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    opponent_one_forgot_duel = models.BooleanField(default=False)
    opponent_two_forgot_duel = models.BooleanField(default=False)

    is_random = models.BooleanField(default=False, blank=True, null=True)

    def are_opponents_friends(self):
        if self.opponent_two is None:
            return False
        return self.opponent_one.is_friend(self.opponent_two) and self.is_random is False

    def is_duel_forgotten(self, user):
        if self.opponent_one == user and self.opponent_one_forgot_duel:
            return True
        if self.opponent_two == user and self.opponent_two_forgot_duel:
            return True
        return False

    def forget_duel(self, user):
        """
        Forgets duel so that it's not shown to user anymore.
        * Returns True if both opponents forgot the duel
        * Return False otherwise
        """
        if self.opponent_one == user:
            self.opponent_one_forgot_duel = True
        elif self.opponent_two == user:
            self.opponent_two_forgot_duel = True

        self.save()
        if self.opponent_one_forgot_duel is True and self.opponent_two_forgot_duel is True:
            return True

        return False

    def get_opponent(self, user):
        if self.opponent_one == user:
            return self.opponent_two
        else:
            return self.opponent_one

    def user_in_instance(self, user):
        if self.opponent_one == user:
            return self.opponent_one
        elif self.opponent_two == user:
            return self.opponent_two
        return None

    def get_status_for_user(self, user):
        if self.opponent_one.id == user.id:
            if self.status == DuelStatus.OPPONENT_ONE_WON:
                return 1
            elif self.status == DuelStatus.OPPONENT_TWO_WON:
                return 2
        else:
            if self.status == DuelStatus.OPPONENT_ONE_WON:
                return 2
            elif self.status == DuelStatus.OPPONENT_TWO_WON:
                return 1

        return self.status


    def __str__(self) -> str:
        return f"{self.pk}. {self.opponent_one.first_name} vs {bot_or_name(self.opponent_two)}"

def get_users_duel(user_one, user_two, **kwargs):
    duel = DuelInstance.objects.filter(
        opponent_one=user_one,
        opponent_two=user_two,
        **kwargs).first()

    if duel is not None:
        return duel

    return DuelInstance.objects.filter(
        opponent_one=user_two,
        opponent_two=user_one,
        **kwargs).first()


class RoundInfo(models.Model):
    position_in_sequence = models.IntegerField()
    total_score = models.FloatField(default=0)

    status = models.IntegerField(choices=RoundStatusType.choices,
                                      default=RoundStatusType.NOT_STARTED)
    duel = models.ForeignKey(DuelInstance, on_delete=CASCADE)
    user = models.ForeignKey(User, on_delete=CASCADE, blank=True, null=True)
    skipped = models.BooleanField(default=False, blank=True, null=True)

    opponent_round = models.OneToOneField(
        "self",
        on_delete=models.CASCADE,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"Round {self.pk}. Duel {self.duel.pk}. " + \
            f"{self.position_in_sequence + 1}: " + \
            f"{bot_or_name(self.user)}({int(self.total_score)}) vs " + \
            f"{bot_or_name(self.opponent_round.user)}({int(self.opponent_round.total_score)})"
    

class TaskInfo(models.Model):
    position_in_sequence = models.IntegerField()
    score = models.FloatField(default=0)

    status = models.IntegerField(choices=TaskStatusType.choices,
                                      default=TaskStatusType.IN_PROGRESS)

    task_id = models.BigIntegerField()
    task_type = models.IntegerField(choices=TaskType.choices)

    round = models.ForeignKey(RoundInfo, on_delete=CASCADE)
    chosen_options = models.CharField(max_length=200, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"Round {self.round.position_in_sequence+1}. Task {self.position_in_sequence+1}. by {bot_or_name(self.round.user)}"

