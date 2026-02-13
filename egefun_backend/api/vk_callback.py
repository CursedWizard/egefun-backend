import logging
from typing import TypedDict

from django.core.exceptions import MultipleObjectsReturned
from django.http.response import HttpResponse
from api.validator import get_or_create_user

from users.models import User


class CreateSubscriptionType(TypedDict):
    # сумма в рублях
    amount: int
    # сумма без комиссии (в рублях)
    amount_without_fee: float
    user_id: int

def handle_create_subscription(object: CreateSubscriptionType):
    user, _ = get_or_create_user(str(object.get("user_id")))
    user.is_subscriber = True
    user.subscription_price = object.get("amount")
    user.save()

    return HttpResponse("ok")

class ExpireSubscriptionType(TypedDict):
    user_id: int

def handle_expire_subscription(object: ExpireSubscriptionType):
    user, _ = get_or_create_user(str(object.get("user_id")))
    user.is_subscriber = False
    user.subscription_price = 0
    user.save()

    return HttpResponse("ok")

actionByType = {
    # return confirmation string
    "confirmation": lambda: HttpResponse("asdhas"),
    "donut_subscription_create": handle_create_subscription,
    "donut_subscription_expired": handle_expire_subscription,
    "donut_subscription_cancelled": handle_expire_subscription
}
