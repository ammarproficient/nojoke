from django.contrib import admin
from .models import Notification, Message, Friendship

# Notification normal register
admin.site.register(Notification)

# Message custom admin
class MessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'sender', 'receiver', 'text', 'timestamp')  # table main show karne ke liye
    search_fields = ('text', 'sender__username')  # search bar
    list_filter = ('timestamp',)  # right side filter

admin.site.register(Message, MessageAdmin)
admin.site.register(Friendship)