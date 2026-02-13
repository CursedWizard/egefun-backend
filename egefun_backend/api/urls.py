import logging
from typing import Any

from django.contrib import admin
from django.http.request import HttpRequest
from django.http.response import HttpResponse
from django.urls import path
from strawberry.django.views import AsyncGraphQLView
from egefun.settings import DEBUG, TEST_GRAPHQL
from . import views

from api.schema import schema
from api.validator import validate_user
from duels.controllers import get
from users.models import User
from utils.BaseTestDuelClass import USER_ONE_ID, USER_TWO_ID

class MyGraphQLView(AsyncGraphQLView):
    async def get_context(self, request: HttpRequest, response: HttpResponse) -> Any:
        headers = request.headers

        browser = headers.get("User-Agent", "firefox").split(" ").pop()
        user_vk_id = headers.get("User-VK-id", None)
        user_auth_code = headers.get("User-auth-code", None)

        result = "ok"

        user = await validate_user(user_vk_id, user_auth_code)
        if not user:
            result = "error"

        if TEST_GRAPHQL:
            user = await get(User.objects, vk_id="idRoot")

        return {
            "browser": browser,
            "user_vk_id": user_vk_id,
            "user": user,
            "result": result
        }


urlpatterns = [
    path('check-auth', views.auth),
    path('admin/', admin.site.urls),
    path('create-user', views.create_new_user),
    # vk callbacks
    path('qg9SQVnF7CKYGuQY', views.vk_callback),
    path("graphql", MyGraphQLView.as_view(schema=schema, graphiql=DEBUG is True))
]
