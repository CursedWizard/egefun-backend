from django.contrib import admin
from django.db.models.query import QuerySet

from django.http.request import HttpHeaders, HttpRequest
from tasks.models import SubjectType

from tasks.types import RoundStatusType, TaskStatusType
from .models import DuelHistory, DuelInstance, RoundInfo, TaskInfo
from wait_queue.wait_queue import queue


# Register your models here.
class DuelHistoryAdmin(admin.ModelAdmin):
    readonly_fields = ('id', 'opponent_one', 'opponent_two')
    search_fields = ['id']

class DuelInstanceAdmin(admin.ModelAdmin):
    readonly_fields = ('id', 'created_at', 'updated_at', 'opponent_one', 'opponent_two')
    search_fields = ['id']

    def delete_queryset(self, request: HttpRequest, queryset: QuerySet[DuelInstance]) -> None:
        for obj in queryset:
            if obj.opponent_two is None:
                queue.remove(SubjectType(obj.subject), obj.opponent_one.vk_id)

        return super().delete_queryset(request, queryset) #type: ignore

    def delete_model(self, request: HttpRequest, obj: DuelInstance) -> None:
        if obj.opponent_two is None:
            queue.remove(SubjectType(obj.subject), obj.opponent_one.vk_id)
        return super().delete_model(request, obj)


task_info_status_by_round_status = {
        RoundStatusType.WON: TaskStatusType.CORRECT,
        RoundStatusType.LOST: TaskStatusType.WRONG,
        RoundStatusType.DRAW: TaskStatusType.PART_CORRECT,
        RoundStatusType.IN_PROGRESS: TaskStatusType.IN_PROGRESS,
        RoundStatusType.COMPLETED_UNDETERMINED: TaskStatusType.CORRECT,
}

class RoundInfoAdmin(admin.ModelAdmin):
    def save_model(self, request, obj, form, change):
        old_round = RoundInfo.objects.get(id=obj.id)

        tasks_by_round = TaskInfo.objects.filter(round=old_round)

        if obj.status == RoundStatusType.IN_PROGRESS:
            tasks_by_round.update(status=TaskStatusType.IN_PROGRESS)
            obj.total_score = 0

        super().save_model(request, obj, form, change)

    readonly_fields = ('id', 'created_at', 'updated_at', 'opponent_round', 'user', 'duel')
    search_fields = ['id', "user__first_name", "opponent_round__user__first_name", "total_score"]

class TaskInfoAdmin(admin.ModelAdmin):
    readonly_fields = ('id', 'round', 'position_in_sequence')
    search_fields = ['round__id']

admin.site.register(DuelHistory, DuelHistoryAdmin)
admin.site.register(DuelInstance, DuelInstanceAdmin)
admin.site.register(RoundInfo, RoundInfoAdmin)
admin.site.register(TaskInfo, TaskInfoAdmin)
