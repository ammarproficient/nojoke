from django.shortcuts import render
from .models import Notification, Message, Friendship
from django.contrib.auth import get_user_model
from django.http import JsonResponse
from django.views.decorators.http import require_GET

User = get_user_model()


# ✅ Helper function: check if 2 users are friends
def are_friends(user1, user2):
    return Friendship.objects.filter(
        from_user=user1, to_user=user2, accepted=True
    ).exists() or Friendship.objects.filter(
        from_user=user2, to_user=user1, accepted=True
    ).exists()


def home(request):
    if not request.user.is_authenticated:
        return render(request, "chat/home.html", {"notifications": []})

    # ✅ sirf current user ke notifications
    notifications = Notification.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "chat/home.html", {"notifications": notifications})


@require_GET
def search_users(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=401)

    query = request.GET.get("q", "").strip()
    if not query:
        return JsonResponse([], safe=False)

    # ✅ friend ids (both directions)
    friends = Friendship.objects.filter(
        from_user=request.user, accepted=True
    ).values_list("to_user_id", flat=True)
    reverse_friends = Friendship.objects.filter(
        to_user=request.user, accepted=True
    ).values_list("from_user_id", flat=True)

    friend_ids = list(friends) + list(reverse_friends)

    users = User.objects.filter(
        username__icontains=query,
        id__in=friend_ids
    ).exclude(id=request.user.id)[:10]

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

    # ✅ use helper function
    if not are_friends(request.user, other_user):
        return JsonResponse({"error": "Not friends"}, status=403)

    # ✅ fetch conversation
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
