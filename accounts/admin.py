from django.contrib import admin
from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "tech_stack", "location", "follower_count", "created_at"]
    list_filter = ["tech_stack", "created_at"]
    search_fields = ["user__username", "user__email", "bio", "location"]
    readonly_fields = ["created_at", "updated_at"]
