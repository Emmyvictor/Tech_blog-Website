from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Count, Q
from django.views.generic import DetailView
from .forms import UserRegisterForm, UserLoginForm, UserUpdateForm, ProfileUpdateForm
from .models import Profile
from blog.models import Post


def register(request):
    if request.user.is_authenticated:
        return redirect("blog:home")

    if request.method == "POST":
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get("username")
            messages.success(
                request, f"Account created for {username}! You can now log in."
            )
            return redirect("accounts:login")
    else:
        form = UserRegisterForm()

    return render(request, "accounts/register.html", {"form": form})


def user_login(request):
    if request.user.is_authenticated:
        return redirect("blog:home")

    if request.method == "POST":
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {username}!")
                next_page = request.GET.get("next", "blog:home")
                return redirect(next_page)
    else:
        form = UserLoginForm()

    return render(request, "accounts/login.html", {"form": form})


@login_required
def user_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("blog:home")


@login_required
def profile(request, username):
    user = get_object_or_404(User, username=username)
    posts = Post.objects.filter(author=user, status="published").order_by("-created_at")

    # Check if current user is following this profile
    is_following = False
    if request.user.is_authenticated:
        is_following = user.profile.followers.filter(id=request.user.id).exists()

    context = {
        "profile_user": user,
        "posts": posts,
        "is_following": is_following,
        "post_count": posts.count(),
    }
    return render(request, "accounts/profile.html", context)


@login_required
def edit_profile(request):
    if request.method == "POST":
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(
            request.POST, request.FILES, instance=request.user.profile
        )

        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, "Your profile has been updated!")
            return redirect("accounts:profile", username=request.user.username)
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=request.user.profile)

    context = {"u_form": u_form, "p_form": p_form}
    return render(request, "accounts/edit_profile.html", context)


@login_required
def follow_unfollow(request, username):
    user_to_follow = get_object_or_404(User, username=username)

    if request.user == user_to_follow:
        messages.warning(request, "You cannot follow yourself!")
        return redirect("accounts:profile", username=username)

    profile = user_to_follow.profile

    if profile.followers.filter(id=request.user.id).exists():
        profile.followers.remove(request.user)
        messages.info(request, f"You unfollowed {username}")
    else:
        profile.followers.add(request.user)
        messages.success(request, f"You are now following {username}")

        # Create notification
        from engagement.models import Notification

        Notification.objects.create(
            recipient=user_to_follow, sender=request.user, notification_type="follow"
        )

    return redirect("accounts:profile", username=username)


@login_required
def followers_list(request, username):
    user = get_object_or_404(User, username=username)
    followers = user.profile.followers.all()

    context = {
        "profile_user": user,
        "followers": followers,
    }
    return render(request, "accounts/followers.html", context)


@login_required
def following_list(request, username):
    user = get_object_or_404(User, username=username)
    following = User.objects.filter(profile__followers=user)

    context = {
        "profile_user": user,
        "following": following,
    }
    return render(request, "accounts/following.html", context)
