from django.shortcuts import render
from .models import Notification

def home(request):
    notifications = Notification.objects.all()
    return render(request, "chat/home.html", {"notifications": notifications})
