
from duels.controllers import async_get_rounds_by_duel, async_get_tasks_by_round


async def print_round_tasks(round):
    tasks = await async_get_tasks_by_round(round=round)

    message = ""

    for task in tasks:
        message += f"Task {task.position_in_sequence}: #id: {task.task_id}" + \
            f" #type: {task.task_type}  #status: {task.status};\n"

    message += "--------------------\n"
    print(message)


async def print_duel_instance_details(duel):
    user_rounds, opponent_rounds = await async_get_rounds_by_duel(duel)
    print(f"Duel between {duel.opponent_one} and {duel.opponent_two}. Status: {duel.status}")

    print("User rounds:")
    for idx, round in enumerate(user_rounds):
        print(f"Round {idx+1}. #total_score: {round.total_score} #status: {round.status}")
        await print_round_tasks(round)

    print("Opponent rounds:")
    for idx, round in enumerate(opponent_rounds):
        print(f"Round {idx+1}. #total_score: {round.total_score} #status: {round.status}")
        await print_round_tasks(round)
