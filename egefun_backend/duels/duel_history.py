from django.core.exceptions import MultipleObjectsReturned, ObjectDoesNotExist
from duels.models import DuelHistory


def sort_users(user_one, user_two):
    users = [user_one, user_two]
    users.sort(key=lambda user: user.id, reverse=True)
    return users


def get_duel_total_stats(user, duel):
    if duel.opponent_one is None or duel.opponent_two is None:
        return (0, 0)

    users = sort_users(duel.opponent_one, duel.opponent_two)
    try:
        duel_history = DuelHistory.objects.get(
            opponent_one=users[0],
            opponent_two=users[1]
        )
        return duel_history.user_wins_defeats(user)

    except (ObjectDoesNotExist, MultipleObjectsReturned):
        return (0, 0)


def create_or_get_duel_history(user, opponent):
    if user is None or opponent is None:
        return None

    users = sort_users(user, opponent)

    try:
        duel_history = DuelHistory.objects.get(
            opponent_one=users[0],
            opponent_two=users[1]
        )
    except (ObjectDoesNotExist, MultipleObjectsReturned):
        duel_history = DuelHistory(
            opponent_one=users[0],
            opponent_two=users[1]
        )
        duel_history.save()

    return duel_history


def update_user_winrate(user, opponent, wins):
    """
    * user - User object for which we update wins and defeats
    * opponent - User object, who is an opponent of the user,
    * wins of user
    """

    duel_history = create_or_get_duel_history(user, opponent)
    if duel_history is None:
        return

    if duel_history.opponent_one.id == user.id:
        duel_history.wins += wins
    else:
        duel_history.defeats += wins

    duel_history.save()
