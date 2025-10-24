from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Comment, Like, Notification
from accounts.models import Profile


@receiver(post_save, sender=Comment)
def create_comment_notification(sender, instance, created, **kwargs):
    if created:
        # Notify post author about new comment
        if instance.author != instance.post.author:
            Notification.objects.create(
                recipient=instance.post.author,
                sender=instance.author,
                notification_type="comment",
                post=instance.post,
                comment=instance,
            )

        # Notify parent comment author about reply
        if instance.parent and instance.author != instance.parent.author:
            Notification.objects.create(
                recipient=instance.parent.author,
                sender=instance.author,
                notification_type="reply",
                post=instance.post,
                comment=instance,
            )


@receiver(post_save, sender=Like)
def create_like_notification(sender, instance, created, **kwargs):
    if created and instance.user != instance.post.author:
        Notification.objects.create(
            recipient=instance.post.author,
            sender=instance.user,
            notification_type="like",
            post=instance.post,
        )
