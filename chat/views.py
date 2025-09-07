from django.shortcuts import render
from .models import Notification
from django.contrib.auth import get_user_model
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from .models import Message

User = get_user_model()


def home(request):
    notifications = Notification.objects.all()
    return render(request, "chat/home.html", {"notifications": notifications})


@require_GET
def search_users(request):
    query = request.GET.get("q", "")
    users = User.objects.filter(username__icontains=query).exclude(id=request.user.id)[:10]
    data = [{"id": u.id, "username": u.username} for u in users]
    return JsonResponse(data, safe=False)


@require_GET
def get_conversation(request, user_id):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=401)

    try:
        other_user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return JsonResponse({"error": "User not found"}, status=404)

    messages = Message.objects.filter(
        sender__in=[request.user, other_user],
        receiver__in=[request.user, other_user]
    ).order_by("timestamp")

    data = [
        {
            "sender": msg.sender.username,
            "receiver": msg.receiver.username,
            "text": msg.text,
            "timestamp": msg.timestamp.isoformat(),
        }
        for msg in messages
    ]
    return JsonResponse(data, safe=False)

