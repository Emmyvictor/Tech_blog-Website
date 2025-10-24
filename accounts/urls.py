from django.urls import path
from . import views

app_name = "accounts"

urlpatterns = [
    path("register/", views.register, name="register"),
    path("login/", views.user_login, name="login"),
    path("logout/", views.user_logout, name="logout"),
    path("profile/<str:username>/", views.profile, name="profile"),
    path("edit-profile/", views.edit_profile, name="edit_profile"),
    path("follow/<str:username>/", views.follow_unfollow, name="follow_unfollow"),
    path("profile/<str:username>/followers/", views.followers_list, name="followers"),
    path("profile/<str:username>/following/", views.following_list, name="following"),
]
