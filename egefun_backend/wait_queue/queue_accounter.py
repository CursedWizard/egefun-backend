import redis
from tasks.models import SubjectType

class QueueAccounter:
    """
    Keeps a track of all the users that are in queue
    to keep one connection per user
    """
    __r__ = redis.Redis(host='redis', port=6379, db=0, decode_responses=True)
    hash_name = "queue_hash"

    def __init__(self):
        rows = self.get_all()
        for key in rows.keys():
            self.remove_from_queue(key)

    def put_in_queue(self, vk_id: str):
        self.__r__.hset(self.hash_name, vk_id, "1")

    def remove_from_queue(self, vk_id: str):
        self.__r__.hdel(self.hash_name, vk_id)

    def is_in_queue(self, vk_id: str):
        return self.__r__.hexists(self.hash_name, vk_id)

    def get_all(self):
        return self.__r__.hgetall(self.hash_name)


queue_accounter = QueueAccounter()
