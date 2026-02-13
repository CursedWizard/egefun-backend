from typing import Mapping, TypeVar, Union
import redis

_Key = Union[str, bytes]
_Value = Union[str, int]

class Leaderboard:
    __r__ = redis.Redis(host='redis', port=6379, db=0, decode_responses=True)
    __set_name__ = "leaderboard"

    def __init__(self, board_name: str) -> None:
        self.__set_name__ = board_name

    def clear(self):
        self.__r__.flushdb()
        
    def __add__(self, mapping: Mapping[_Key, _Value]):
        self.__r__.zadd(self.__set_name__, mapping)

    def __update__(self, mapping: Mapping[_Key, _Value]):
        self.__r__.zadd(self.__set_name__, mapping)

    def remove_user(self, vk_id):
        self.__r__.zrem(self.__set_name__, vk_id)

    def add_user(self, vk_id):
        self.__add__({vk_id: 0})

    def update_user(self, vk_id: str, score: int):
        self.__add__({vk_id: score})

    def get_user_position(self, vk_id: str):
        return self.__r__.zrank(self.__set_name__, vk_id)

    def get_user_range(self, range: int):
        return self.__r__.zrevrange(self.__set_name__, 0, range)


leaderboard_gems = Leaderboard("leaderboard_gems")
leaderboard_exp = Leaderboard("leaderboard_exp")

