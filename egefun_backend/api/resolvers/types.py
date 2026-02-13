from tasks.models import SubjectType
from users.schema import UserType
from typing import List, Optional
import strawberry
import datetime


@strawberry.type
class CheckAnswersType:
    message: str

@strawberry.type
class DuelType:
    duel_id: int
    user: Optional[UserType]
    opponent: Optional[UserType]
    round_wins: int
    round_defeats: int
    active_round: int
    subject: int
    status: int
    are_friends: Optional[bool]

@strawberry.type
class ExtendedDuelType(DuelType):
    active_opponent_round_status: int

@strawberry.type
class DuelsType:
    your_turn: List[ExtendedDuelType]
    opponent_turn: List[ExtendedDuelType]
    finished_duels: List[ExtendedDuelType]


@strawberry.type
class TaskInfoType:
    status: int
    score: float
    chosen_options: Optional[str]


@strawberry.type
class RoundInfoType:
    tasks: List[TaskInfoType]
    total_score: float
    status: int
    updated_at: datetime.datetime


@strawberry.type
class DuelInfoType(DuelType):
    user_rounds: List[RoundInfoType]
    opponent_rounds: List[RoundInfoType]
    status: int
    total_wins: int
    total_defeats: int


@strawberry.type
class CommaTaskType:
    comma_text: str
    content: str


@strawberry.type
class ChooseTaskType:
    options: List[str]
    number_of_options: int

@strawberry.type
class BinaryTaskType:
    additional_text: str


@strawberry.type
class BaseTaskType:
    description: str
    seconds_to_answer: int
    comma_task: Optional[CommaTaskType]
    choose_task: Optional[ChooseTaskType]
    binary_task: Optional[BinaryTaskType]


@strawberry.type
class StartRoundType:
    started: bool
    tasks: Optional[List[BaseTaskType]]
