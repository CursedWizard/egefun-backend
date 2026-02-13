from django.urls import re_path, path

from wait_queue.consumers import QueueConsumer
from duels.consumers import DuelManagerConsumer

websocket_urlpatterns = [
        path('ws/wait_queue/<room_id>/', QueueConsumer.as_asgi()), # type: ignore
        path('ws/duel/<duel_id>/', DuelManagerConsumer.as_asgi()), # type: ignore
]
