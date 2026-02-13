import logging
import os
import secrets
from typing import Literal, Mapping, Optional
from base64 import b64encode
from collections import OrderedDict
from hashlib import sha256
from hmac import HMAC
from urllib.parse import urlencode

from django.core.exceptions import ObjectDoesNotExist
from duels.controllers import get
from egefun.settings import APP_ID, VK_SECRET
from users.models import User
from utils.base64 import unbase64
from utils.decode_data import decode_data


def check_hash_valid(user_vk_id: str, app_id: str, time: int, sign: str, secret: str) -> bool:
    """
    Check VK Apps signature
    """
    query = {}
    query["ts"] = time
    query["user_id"] = user_vk_id
    query["app_id"] = app_id

    vk_subset = OrderedDict(sorted(x for x in query.items()))
    hash_code = b64encode(
        HMAC(secret.encode(), urlencode(
                vk_subset,
                doseq=True).encode(),
            sha256).digest())
    decoded_hash_code = hash_code.decode(
        'utf-8')[:-1].replace('+', '-').replace('/', '_')
    return sign == decoded_hash_code


async def check_friend_valid(friend_hash: str) -> Optional[User]:
    parsed_data = decode_data(3, friend_hash)

    logging.debug(friend_hash)
    if parsed_data is None:
        logging.debug("Encoded data is corrupt")
        return None
    try:
        user_vk_id = parsed_data[0]
        time = int(parsed_data[1])
        sign = parsed_data[2]
    except ValueError:
        return None

    if check_hash_valid(user_vk_id, APP_ID, time, sign, VK_SECRET):
        return await get(User.objects, vk_id=user_vk_id)
    else:
        logging.debug("Hashed friend data is corrupt")

    return None


def is_valid(query: dict, secret: str) -> bool:
    """
    Check VK Apps signature
    @refernce https://vk.com/dev/vk_apps_docs3
    """
    if query.get("sign", None) is None:
        return False

    vk_subset = OrderedDict(
        sorted(x for x in query.items() if x[0][:3] == "vk_"))
    hash_code = b64encode(
        HMAC(secret.encode(), urlencode(
                vk_subset,
                doseq=True).encode(),
            sha256).digest())
    decoded_hash_code = hash_code.decode(
        'utf-8')[:-1].replace('+', '-').replace('/', '_')
    return query["sign"] == decoded_hash_code


def make_token():
    """
    Creates a cryptographically-secure, URL-safe string
    """
    return secrets.token_urlsafe(16)


