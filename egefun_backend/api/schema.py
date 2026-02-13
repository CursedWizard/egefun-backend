import logging
from typing import Any, List, Optional, Union
import strawberry
from strawberry import field, permission
from strawberry.extensions import Extension, AddValidationRules
from graphql.validation import NoSchemaIntrospectionCustomRule
from api.resolvers import *
from strawberry.types import ExecutionContext
from api.types import ContextType
from egefun.settings import DEBUG
from graphql import (
    ASTValidationRule,
    ExecutionResult as GraphQLExecutionResult,
    specified_rules,
    GraphQLError
)

logger = logging.getLogger("strawberry.execution")

@strawberry.type
class Query():
    getDuels: DuelsType = field(resolver=get_duels)
    getUser: UserType = field(resolver=get_user)
    # getTasks: List[duels_schema.BaseTaskType] = field(resolver=duels_schema.getTasks)
    getDuelInfo: DuelInfoType = field(resolver=get_duel_info)
    canStartDuel: CanStartDuelType = field(resolver=can_start_duel)
    getLeaderboard: GetLeaderboardType = field(resolver=get_leaderboard)
    getStaleRounds: str = field(resolver=get_stale_rounds)
    getFriends: List[FriendListType] = field(resolver=get_friends)
    getNextDuel: Optional[GetNextDuelType] = field(resolver=get_next_duel)


@strawberry.type
class Mutation:
    checkAnswers: CheckAnswersType = field(resolver=check_answers)
    startRound: StartRoundType = field(resolver=start_round)
    forgetDuel: ForgetDuelType = field(resolver=forget_duel)
    buyHearts: BuyHeartsType = field(resolver=buy_hearts)
    updateBaseInfo: UpdateBaseInfoType = field(resolver=update_base_info)
    rewardHeart: RewardHeartType = field(resolver=reward_heart)
    rewardRecordTime: RewardHeartType = field(resolver=reward_record_time)
    addToFavourite: MutationResultType = field(resolver=add_to_favourite_reward)


class MyExtension(Extension):

    def on_request_start(self):
        """
        Checks whether user is authenticated or not.
        Performs data validation.
        """
        # Skip data validation in development mode
        if DEBUG:
            return 

        context: ContextType = self.execution_context.context
        if context.get("result") != "ok":
            self.execution_context.result = GraphQLExecutionResult(
                data=None,
                errors=[GraphQLError("DataValidationError")],
            )


class MySchema(strawberry.Schema):
    def process_errors(self, errors: List[GraphQLError], execution_context: ExecutionContext) -> None:
        """
        Ignore custom error 'DataValidationError'
        """
        for error in errors:
            # A GraphQLError wraps the underlying error so we have to access it
            # through the `original_error` property
            # https://graphql-core-3.readthedocs.io/en/latest/modules/error.html#graphql.error.GraphQLError
            if error.message == "DataValidationError":
                continue
            actual_error = error.original_error or error
            logger.error(actual_error, exc_info=actual_error)


extensions: list[Any] = [MyExtension]
if not DEBUG:
    extensions.append(AddValidationRules([NoSchemaIntrospectionCustomRule]))

schema = MySchema(query=Query, mutation=Mutation, extensions=extensions)

