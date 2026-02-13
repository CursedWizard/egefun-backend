import random
from django.conf import settings
from users.models import User
from utils.time_tools import date_from_seconds, happened_today, now_timestamp


def gift_user(user: User) -> bool:
    if user.heart_gifted_time is not None and \
            happened_today(date_from_seconds(user.heart_gifted_time)):
        return False

    user.hearts += 1
    user.heart_gifted_time = now_timestamp()
    
    return True


def update_user_data(user: User, data: dict, time: int) -> None:
    user.last_time_visited_app = time
    user.visited_app_times += 1
    if data:
        user.first_name = data.get("first_name", "")
        user.last_name = data.get("last_name", "")
        user.photo_200 = data.get("photo_200", "")
        user.photo_100 = data.get("photo_100", "")


def update_new_user(user: User, name: str) -> User:
    user.last_time_visited_app = now_timestamp()
    user.visited_app_times += 1
    user.first_name = name
    user.last_name = ""
    avatar = get_random_avatar()
    user.photo_200 = avatar
    user.photo_100 = avatar
    user.is_vk_registered = False

    return user


def get_random_avatar() -> str:
    avatar_name = "bot" + str(random.randint(1, 20)) + ".png"
    return settings.APP_URL + settings.MEDIA_URL + avatar_name
