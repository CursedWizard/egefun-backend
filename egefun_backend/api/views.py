import json
import logging
import os
from typing import Any, TypedDict

from django.http import HttpResponse, JsonResponse
from django.views.decorators.clickjacking import xframe_options_exempt
from api.validator import get_or_create_user

from egefun.settings import VK_SECRET, VK_SERVICE_TOKEN
from users.models import User
from utils.auth_helpers import gift_user, update_new_user, update_user_data
from utils.check_hash import is_valid, make_token
from utils.get_users_data import get_user_data
from utils.html_inject import html_inject
from .vk_callback import actionByType


@xframe_options_exempt
def auth(request):
    query = {}
    for q in request.GET.keys():
        query[q] = request.GET[q]

    vk_id = query.get('vk_user_id', None)
    if vk_id is None:
        logging.info("Login Error: No vk_id provided")
        return HttpResponse('Login Error: No vk_id provided', status=401)

    if not is_valid(query=query, secret=VK_SECRET):
        logging.info("Authorization Error: sign is not valid")
        return HttpResponse(
            'Authorization Error: sign is not valid',
            status=401)

    user_data = get_user_data(vk_id, VK_SERVICE_TOKEN)
    if not user_data:
        return HttpResponse('Login Error: User doesnt exist', status=401)

    user, auth_code = get_or_create_user(vk_id)
    update_user_data(user, user_data, int(query.get("vk_ts", 0)))
    gifted = gift_user(user)

    user.save()

    inject_data = {
        "vkid": vk_id,
        "auth": auth_code,
        "vk_platform": query.get('vk_platform', 'mobile_android'),
        "exempt": user.is_admin or user.is_subscriber or user.visited_app_times <= 2,
        "onboard": user.visited_app_times <= 1,
        "infinite_hearts": user.has_infinite_hearts(),
        "gifted": gifted,
        "app_is_favourite": query.get("vk_is_favorite", "0") == "1",
        "favourite_rewarded": user.add_to_favourite_rewarded,
    }

    return HttpResponse(html_inject(inject_data, "main"))


class TypedData(TypedDict):
    type: str
    object: Any
    group_id: int


@xframe_options_exempt
def vk_callback(request) -> HttpResponse:
    data: TypedData = json.loads(request.body)

    type = data.get("type", None)
    object = data.get("object", None)

    if type is None or actionByType.get(type, None) is None or object is None:
        logging.info("Data is corrupted")
        return HttpResponse("Error")

    return actionByType[type](object)


@xframe_options_exempt
def create_new_user(request):
    query = {}
    for q in request.GET.keys():
        query[q] = request.GET[q]

    uuid = query.get('uuid', None)
    name = query.get('name', None)

    if uuid is None or name is None:
        logging.info("Login Error: No uuid or name provided")
        return JsonResponse({
            "error": "Login Error: No uuid or name provided"
        }, status=401)
    
    user, auth_code = get_or_create_user(uuid)
    update_new_user(user, name)
    gifted = gift_user(user)
    user.save()

    data = {
        "vk_id": uuid,
        "auth_code": auth_code,
        "infinite_hearts": user.has_infinite_hearts(),
        "gifted": gifted,
        "name": name,
        "image": user.photo_200,
    }

    return JsonResponse(data, status=200)
