import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from .models import Message, Friendship

User = get_user_model()


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope["user"]
        self.other_user_id = self.scope["url_route"]["kwargs"]["user_id"]

        # ✅ check friendship before allowing connection
        is_friend = await self.check_friendship(self.user.id, self.other_user_id)
        if not is_friend:
            await self.close()
            return

        ids = sorted([self.user.id, int(self.other_user_id)])
        self.room_group_name = f"chat_{ids[0]}_{ids[1]}"

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        data = json.loads(text_data)
        message = data["message"]

        # save in DB
        await self.save_message(self.user.id, self.other_user_id, message)

        # broadcast
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "chat_message",
                "message": message,
                "sender": self.user.username,
            }
        )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            "message": event["message"],
            "sender": event["sender"]
        }))

    @database_sync_to_async
    def save_message(self, sender_id, receiver_id, text):
        sender = User.objects.get(id=sender_id)
        receiver = User.objects.get(id=receiver_id)
        return Message.objects.create(sender=sender, receiver=receiver, text=text)

    @database_sync_to_async
    def check_friendship(self, user_id, other_user_id):
        """Check if users are friends (accepted=True)."""
        return Friendship.objects.filter(
            from_user_id=user_id, to_user_id=other_user_id, accepted=True
        ).exists() or Friendship.objects.filter(
            from_user_id=other_user_id, to_user_id=user_id, accepted=True
        ).exists()
