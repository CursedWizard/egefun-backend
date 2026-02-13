import json
import logging
import traceback
from typing import Any, Literal, Optional, Tuple, Union
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async

from duels.DuelManager import DuelManager
from api.validator import validate_user
from duels.consumer_client import notify_user_connected
from duels.controllers import get
from tasks.models import SubjectType
from users.models import User
from utils.base64 import unbase64
from .queue_accounter import queue_accounter

from wait_queue.wait_queue import queue

class ChannelManager:
    group_add: Any
    group_send: Any
    group_discard: Any

KEY_NAME = "duel_id"

async def decode_data_and_verify(data: str) -> Optional[Tuple[User, SubjectType]]:
    decoded_data = unbase64(data)
    if ":" not in decoded_data:
        return None

    parsed_data = decoded_data.split(":")
    if len(parsed_data) != 3:
        return None

    try:
        user_vk_id = parsed_data[0]
        auth_code = parsed_data[1]
        subject = SubjectType(int(parsed_data[2]))
    except ValueError:
        return None

    user = await validate_user(user_vk_id, auth_code)

    if not await database_sync_to_async(user.is_eligible_to_start_duel)():
        logging.debug("User is not eligible to start a duel")
        return None

    if queue_accounter.is_in_queue(user_vk_id):
        return None
    else:
        queue_accounter.put_in_queue(user_vk_id)

    return user, subject


async def dec_hearts_if_not_infinite(_user: Union[User, str]):
    if isinstance(_user, str):
        user: User = await get(User.objects, vk_id=_user)
    else:
        user = _user

    if not await database_sync_to_async(user.has_infinite_hearts)():
        await database_sync_to_async(user.dec_hearts)()


class QueueConsumer(AsyncWebsocketConsumer):
    channel_layer: ChannelManager
    connected = False
    left_before_bot = True

    sent_found_opponent = False
    sent_duel_id = False

    async def connect(self):
        encoded_data = self.scope['url_route']['kwargs']['room_id']
        decoded_data = await decode_data_and_verify(encoded_data)

        await self.accept()
        if decoded_data == None:
            logging.debug("Connection denied")
            await self.close()
            return

        self.user = decoded_data[0]
        self.subject = decoded_data[1]
        self.connected = True

        queue_len = queue.length(self.subject)
        logging.debug("Queue len " + str(queue_len))
        if queue_len > 0 and queue.top(self.subject) != self.user.vk_id:
            user_id_in_queue = queue.pop(self.subject)
            self.left_before_bot = False

            duel_manager = await DuelManager.init_by_opponents(user_id_in_queue, self.user.vk_id)
            # Notifying of a found user
            await self.notify_user(message="-1") 

            # If user in queue doesn't have duel with bot
            if await duel_manager.has_duel_with_bot(self.subject) is None:
                await self.notify_group(group=user_id_in_queue, message="-1")

                duel = await duel_manager.create_duel(self.subject, True)
                await dec_hearts_if_not_infinite(user_id_in_queue)
                await self.notify_group(group=user_id_in_queue, message=duel.pk)
            else:
                duel = await duel_manager.replace_bot_with_opponent(self.subject)
                await notify_user_connected(duel.pk, self.user) #type: ignore

            await dec_hearts_if_not_infinite(self.user)
            await self.notify_user(message=duel.pk) # type: ignore

            await self.close_connection()
        else:
            logging.debug("Added to the queue: " + self.user.vk_id)
            queue.push(self.user.vk_id, self.subject)
            await self.add_to_group(self.user.vk_id)


    async def close_connection(self):
        if not self.connected:
            return

        self.connected = False

        queue_accounter.remove_from_queue(self.user.vk_id)

        if self.left_before_bot:
            logging.debug("Removin from queue")
            queue.pop(self.subject)

        await self.channel_layer.group_discard(
            self.user.vk_id,
            self.channel_name
        )

        try:
            await self.close()
        except RuntimeError:
            logging.debug("Already disconnected")


    async def disconnect(self, close_code):
        """Override"""
        await self.close_connection()

    async def receive(self, text_data):
        """
        Override. Receives messages from WebSocket
        """
        if not self.connected:
            return

        text_data_json = json.loads(text_data)
        message = text_data_json['message']

        if message == "give me bot":
            if self.sent_found_opponent:
                return

            self.sent_found_opponent = True
            self.left_before_bot = False

            # Notifying of a found user
            await self.notify_user(message="-1")

            logging.debug("Initializing duel with bot")
            duel_manager = await DuelManager.init_by_opponents(self.user.vk_id, "bot")
            duel = await duel_manager.create_duel(self.subject, True)
            await dec_hearts_if_not_infinite(self.user)
            await self.notify_user(duel.id)
            await self.close_connection()


    async def notify_user(self, message: str):
        """
        Sends connected user a message (-1 or duel_id)
        """
        try:
            await self.send(text_data=json.dumps({
                KEY_NAME: message
            }))
        except Exception as e:
            logging.error("User disconnected:" + \
                    "websockets.exceptions.ConnectionClosedError in wq consumers")

    async def notify_group(self, group: str, message: str):
        await self.channel_layer.group_send(
            group,
            {
                'type': 'notify_all_in_group',
                KEY_NAME: message
            }
        )

    async def add_to_group(self, group: str):
        await self.channel_layer.group_add(
            group,
            self.channel_name
        )

    async def notify_all_in_group(self, event):
        if not self.connected:
            return

        if event[KEY_NAME] == "-1":
            if self.sent_found_opponent is True:
                return
            self.sent_found_opponent = True

        # Send message to WebSocket
        await self.send(text_data=json.dumps({
            KEY_NAME: event[KEY_NAME]
        }))

        if int(event[KEY_NAME]) > 0:
            await self.close_connection()
