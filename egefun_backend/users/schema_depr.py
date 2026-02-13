import asyncio

import strawberry

@strawberry.type
class User:
    name: str
    age: int

@strawberry.type
class Query:
    @strawberry.field
    def hello() -> str:
        return "world"


@strawberry.type
class Mutation:
    @strawberry.field
    def send_message(self, message: str) -> User:
        print("putting on_message")

        return User(name="test", age=100)


schema = strawberry.Schema(query=Query, mutation=Mutation)
