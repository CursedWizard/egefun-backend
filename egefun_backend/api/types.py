
from typing import Any, Dict, Literal, Mapping, TypedDict
from strawberry.types.info import Info


class RootValueType:
    pass

ContextType = Dict[Literal["browser", "user_vk_id", "user", "result"], Any]

ExtendedInfo = Info[ContextType, RootValueType]
