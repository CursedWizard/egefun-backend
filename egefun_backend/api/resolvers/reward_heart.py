import strawberry
from api.types import ExtendedInfo
from egefun.settings import APP_ID, VK_SECRET
from duels.controllers import update_object
from utils.check_hash import check_hash_valid
from users.models import User
import logging

@strawberry.type
class RewardHeartType:
    result: bool
    message: str

async def reward_record_time(self, info: ExtendedInfo, time: int, sign: str) -> RewardHeartType:
    user: User = info.context.get("user")  # type: ignore

    if not check_hash_valid(user.vk_id, APP_ID, time, sign, VK_SECRET):
        logging.debug("Sign is invalid")
        return RewardHeartType(result=False, message="Sign is invalid")

    if user.watch_ad_record_time is not None and time - user.watch_ad_record_time <= 50:
        await update_object(user, last_time_watched_ad=None)
        return RewardHeartType(result=False, message="Invalid time")

    logging.debug("Recording time")
    await update_object(user, watch_ad_record_time=time, last_time_watched_ad=0)
    return RewardHeartType(result=True, message="Time saved")


async def reward_heart(self, info: ExtendedInfo, time: int, sign: str) -> RewardHeartType:
    user: User = info.context.get("user")  # type: ignore

    if not check_hash_valid(user.vk_id, APP_ID, time, sign, VK_SECRET):
        logging.debug("Sign is invalid")
        return RewardHeartType(result=False, message="Sign is invalid")

    if user.last_time_watched_ad is None:
        return RewardHeartType(result=False, message="Invalid time")

    time_diff = time - user.watch_ad_record_time
    # Then we check that an ad was watched
    # in (0, 120) interval
    if time_diff > 0 and time_diff < 120:
        logging.debug("Time difference is ok. Rewarding...")
        await update_object(user, last_time_watched_ad=None, hearts=user.hearts+1)
        return RewardHeartType(result=True, message="rewarded")

    return RewardHeartType(result=False, message="Error")




