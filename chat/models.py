from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notifications")
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    seen = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} - {self.message[:30]}"

class Message(models.Model):
    sender = models.ForeignKey(User, related_name="sent_messages", on_delete=models.CASCADE)
    receiver = models.ForeignKey(User, related_name="received_messages", on_delete=models.CASCADE)
    text = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-timestamp"]

class Friendship(models.Model):
    from_user = models.ForeignKey(User, related_name="friendships_sent", on_delete=models.CASCADE)
    to_user = models.ForeignKey(User, related_name="friendships_received", on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    accepted = models.BooleanField(default=False)  # request accept hui ya nahi

    class Meta:
        unique_together = ('from_user', 'to_user')  # duplicate requests na ho

    def __str__(self):
        status = "Friends" if self.accepted else "Pending"
        return f"{self.from_user.username} → {self.to_user.username} ({status})"

