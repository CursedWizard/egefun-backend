import json
import logging
import traceback
from typing import Any, Literal, NamedTuple, Optional
from asgiref.sync import sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer

from duels.DuelManager import DuelManager
from duels.adapter import ResolveDuelWsInfo, decode_duel_ws_data
from channels.db import database_sync_to_async
from .duel_accounter import duel_accounter


class ChannelManager:
    group_add: Any
    group_send: Any
    group_discard: Any


KEY_NAME = "duel_room_id"

class DuelManagerConsumer(AsyncWebsocketConsumer):
    channel_layer: ChannelManager
    connected = False

    async def connect(self):
        duel_encoded_data = self.scope['url_route']['kwargs']['duel_id']
        decoded_data: Optional[ResolveDuelWsInfo] = await decode_duel_ws_data(duel_encoded_data)

        await self.accept()
        if decoded_data is None:
            logging.debug("Connection denied")
            await self.close()
            return

        self.user, self.duel = decoded_data
        self.connected = True

        await self.add_to_group(str(self.duel.pk))

    async def close_connection(self):
        if not self.connected:
            return

        duel_accounter.untrack_user(self.user.vk_id)
        duel_manager = await DuelManager.init_by_duel(self.user.vk_id, self.duel.pk)
        await duel_manager.nullify_started_round()

        await self.channel_layer.group_discard(
            str(self.duel.pk),
            self.channel_name
        )
        try:
            await self.close()
        except RuntimeError:
            logging.debug("Already disconnected")

        self.connected = False

    async def disconnect(self, close_code):
        await self.close_connection()

    # Receive message from WebSocket
    async def receive(self, text_data):
        if not self.connected:
            return

        text_data_json = json.loads(text_data)
        message = text_data_json['message']
        if message == "give_up":
            duel_manager = await DuelManager.init_by_duel(self.user.vk_id, self.duel.pk)
            await duel_manager.nullify_started_round()


    async def notify_user(self, data):
        try:
            await self.send(text_data=json.dumps(data))
        except Exception as e:
            logging.error("User disconnected:" + \
                    "websockets.exceptions.ConnectionClosedError in duel consumers")


    async def add_to_group(self, group: str):
        await self.channel_layer.group_add(
            group,
            self.channel_name
        )

    async def notify_all_in_group(self, event):
        if not self.connected:
            return

        data = {}
        user_to_notify = event["vk_id"]
        for key in event.keys():
            if key != 'type':
                data[key] = event[key]

        if user_to_notify != self.user.vk_id:
            data["answers"] = ""

        # Send message to WebSocket
        await self.notify_user(data)
