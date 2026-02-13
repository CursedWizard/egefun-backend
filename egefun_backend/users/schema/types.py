import strawberry


@strawberry.type
class UserType:
    vk_id: str
    first_name: str
    last_name: str
    hearts: int
    level: int
    experience: float
    gems: float
    nextExpCap: int
    photo_200: str
