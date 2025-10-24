from engagement.models import Notification


def notifications_processor(request):
    if request.user.is_authenticated:
        unread_notifications = Notification.objects.filter(
            recipient=request.user, is_read=False
        ).count()
        return {"unread_notifications": unread_notifications}
    return {"unread_notifications": 0}
