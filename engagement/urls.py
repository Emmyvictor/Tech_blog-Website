from django.urls import path
from . import views

app_name = "engagement"

urlpatterns = [
    path("comment/add/<slug:slug>/", views.add_comment, name="add_comment"),
    path(
        "comment/delete/<int:comment_id>/", views.delete_comment, name="delete_comment"
    ),
    path("like/<slug:slug>/", views.like_post, name="like_post"),
    path("bookmark/<slug:slug>/", views.bookmark_post, name="bookmark_post"),
    path("notifications/", views.notifications, name="notifications"),
    path(
        "notification/<int:notification_id>/read/",
        views.mark_notification_read,
        name="mark_notification_read",
    ),
    path(
        "notification/<int:notification_id>/delete/",
        views.delete_notification,
        name="delete_notification",
    ),
]
