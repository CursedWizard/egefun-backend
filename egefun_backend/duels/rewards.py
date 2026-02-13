import logging
from duels.controllers import update_object
from users.models import User
from channels.db import database_sync_to_async
from leaderboard.leaderboard import leaderboard_gems, leaderboard_exp

BASE_SCORE = 100
BASE_TIME_BONUS = 25
BASE_EXP = 10
BASE_GEM = 1
MAX_SCORE = BASE_SCORE + BASE_TIME_BONUS

def get_next_exp_cap(level: int):
    return 40 * level * level + 60 * level + 40

def check_level(level: int, exp: int):
    exp_cap = get_next_exp_cap(level)

    if exp >= exp_cap:
        return check_level(level + 1, exp - exp_cap)
    else:
        return level, exp

async def add_rewards(user: User, gems: float, experience: float, hearts: int = 0):
    logging.debug("Setting user's rewards")

    user.experience += experience
    user.total_experience += experience
    user.gems += gems
    user.hearts += hearts

    level, exp = check_level(user.level, user.experience)
    user.level = level
    user.experience = exp

    await update_object(user)

    logging.debug("Updating user's leaderboard_gems position")
    leaderboard_gems.update_user(user.vk_id, user.gems)

    logging.debug("Updating user's leaderboard_exp position")
    leaderboard_exp.update_user(user.vk_id, user.total_experience)


def calculate_rewards(progress: int, time_spent: int, time_given: int, divisor: int = 1):
    if time_spent > time_given or progress == 0:
        return 0, 0, 0

    score = progress * BASE_SCORE / 100 + \
        ((time_given - time_spent) / time_given) * BASE_TIME_BONUS

    exp_earned = score / MAX_SCORE * BASE_EXP
    gems_earned = score / MAX_SCORE * BASE_GEM

    return score, exp_earned / divisor, gems_earned / divisor
