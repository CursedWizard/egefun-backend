import logging
import redis

from tasks.models import SubjectType

class Queue:
    __r__ = redis.Redis(host='redis', port=6379, db=0, decode_responses=True)

    def __init__(self):
        pass

    def push(self, info, subject: SubjectType):
        self.__r__.lpush(subject.name.lower(), info)

    def pop(self, subject: SubjectType):
        return self.__r__.rpop(subject.name.lower())

    def top(self, subject: SubjectType):
        return self.__r__.lindex(subject.name.lower(), self.__r__.llen(subject.name.lower())-1)

    def bottom(self, subject: SubjectType):
        return self.__r__.lindex(subject.name.lower(), 0)

    def length(self, subject: SubjectType):
        return self.__r__.llen(subject.name.lower())

    def remove(self, subject: SubjectType, vk_id: str):
        self.__r__.lrem(subject.name.lower(), -1, vk_id)
        logging.debug("Queue size: " + str(self.length(subject)))

    def clear(self):
        logging.info("Clearing the wait queue...")
        for s in SubjectType:
            while self.length(s) > 0:
                self.pop(s)


queue = Queue()

