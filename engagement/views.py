from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from blog.models import Post
from .models import Comment, Like, Bookmark, Notification
from .forms import CommentForm


@login_required
@require_POST
def add_comment(request, slug):
    post = get_object_or_404(Post, slug=slug, status="published")
    form = CommentForm(request.POST)

    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user

        # Check for parent comment (reply)
        parent_id = request.POST.get("parent_id")
        if parent_id:
            parent_comment = get_object_or_404(Comment, id=parent_id)
            comment.parent = parent_comment

        comment.save()
        messages.success(request, "Comment added successfully!")

    return redirect("blog:post_detail", slug=slug)


@login_required
def delete_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id, author=request.user)
    post_slug = comment.post.slug
    comment.delete()
    messages.success(request, "Comment deleted successfully!")
    return redirect("blog:post_detail", slug=post_slug)


@login_required
@require_POST
def like_post(request, slug):
    post = get_object_or_404(Post, slug=slug, status="published")

    like, created = Like.objects.get_or_create(user=request.user, post=post)

    if not created:
        like.delete()
        liked = False
        message = "Post unliked"
    else:
        liked = True
        message = "Post liked"

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse(
            {"liked": liked, "like_count": post.like_count, "message": message}
        )

    return redirect("blog:post_detail", slug=slug)


@login_required
@require_POST
def bookmark_post(request, slug):
    post = get_object_or_404(Post, slug=slug, status="published")

    bookmark, created = Bookmark.objects.get_or_create(user=request.user, post=post)

    if not created:
        bookmark.delete()
        bookmarked = False
        message = "Bookmark removed"
    else:
        bookmarked = True
        message = "Post bookmarked"

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse({"bookmarked": bookmarked, "message": message})

    messages.success(request, message)
    return redirect("blog:post_detail", slug=slug)


@login_required
def notifications(request):
    notifications = Notification.objects.filter(recipient=request.user).select_related(
        "sender", "post", "comment"
    )

    # Mark all as read
    if request.GET.get("mark_read") == "all":
        notifications.update(is_read=True)
        return redirect("engagement:notifications")

    context = {
        "notifications": notifications,
        "unread_count": notifications.filter(is_read=False).count(),
    }
    return render(request, "engagement/notifications.html", context)


@login_required
def mark_notification_read(request, notification_id):
    notification = get_object_or_404(
        Notification, id=notification_id, recipient=request.user
    )
    notification.is_read = True
    notification.save()

    # Redirect to the related content
    if notification.post:
        return redirect("blog:post_detail", slug=notification.post.slug)
    elif notification.notification_type == "follow":
        return redirect("accounts:profile", username=notification.sender.username)

    return redirect("engagement:notifications")


@login_required
def delete_notification(request, notification_id):
    notification = get_object_or_404(
        Notification, id=notification_id, recipient=request.user
    )
    notification.delete()
    messages.success(request, "Notification deleted!")
    return redirect("engagement:notifications")
