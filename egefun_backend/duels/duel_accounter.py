import redis


class DuelAccounter:
    """
    Keeps a track of all the users connected to some duel
    to keep only one connection per user
    """
    __r__ = redis.Redis(host='redis', port=6379, db=0, decode_responses=True)
    hash_name = "duel_hash"

    def __init__(self):
        users = self.get_all()
        for user in users.keys():
            self.untrack_user(user)

    def track_user(self, vk_id: str, duel_id: int):
        self.__r__.hset(self.hash_name, vk_id, duel_id)

    def untrack_user(self, vk_id: str):
        self.__r__.hdel(self.hash_name, vk_id)

    def get_duel(self, vk_id: str):
        return self.__r__.hget(self.hash_name, vk_id)

    def is_tracked(self, vk_id: str):
        return self.__r__.hexists(self.hash_name, vk_id)

    def get_all(self):
        return self.__r__.hgetall(self.hash_name)


duel_accounter = DuelAccounter()
