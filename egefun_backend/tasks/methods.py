from typing import List, Literal, TypeVar

from .types import TaskStatusType

StatusType = Literal['wrong', 'correct', 'part-correct']
_StrOrInt = TypeVar("_StrOrInt", str, int)


def general_check_answers(
        chosen_options: List[_StrOrInt],
        answer_list: List[_StrOrInt]):
    progress_solved = 100
    status: TaskStatusType = TaskStatusType.CORRECT

    if len(chosen_options) == 0:
        progress_solved = 0
        status = TaskStatusType.WRONG

    for option in chosen_options:
        # not in the list
        if answer_list.count(option) == 0:
            progress_solved = 0
            status = TaskStatusType.WRONG

    not_all_chosen = False
    for answer in answer_list:
        # if some of the answers is missing
        if chosen_options.count(answer) == 0:
            not_all_chosen = True

    if status == TaskStatusType.CORRECT and not_all_chosen:
        progress_solved = int(len(chosen_options) / len(answer_list) * 100)
        status = TaskStatusType.PART_CORRECT

    return (status, progress_solved)
