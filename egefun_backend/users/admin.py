from typing import Any
from django.contrib import admin

from egefun.settings import DEBUG
from .models import User
from leaderboard.leaderboard import leaderboard_gems, leaderboard_exp


# Register your models here.

class UserAdmin(admin.ModelAdmin):
    if DEBUG:
        readonly_fields = ('id', 'opponents')
    else:
        readonly_fields = ('id', 'opponents' )

    search_fields = ['vk_id','first_name', 'last_name']
    raw_id_fields = ['friends', 'opponents']

    def save_model(self, request: Any, obj: User, form: Any, change: Any) -> None:
        leaderboard_gems.update_user(obj.vk_id, obj.gems)
        leaderboard_exp.update_user(obj.vk_id, obj.total_experience)
        return super().save_model(request, obj, form, change)

admin.site.register(User, UserAdmin)
