from django.contrib import admin
from .models import Category, Post


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "created_at"]
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ["name", "description"]


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ["title", "author", "category", "status", "views", "created_at"]
    list_filter = ["status", "category", "created_at", "published_at"]
    search_fields = ["title", "content", "author__username"]
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ["views", "reading_time", "created_at", "updated_at"]
    date_hierarchy = "created_at"

    fieldsets = (
        (
            "Post Information",
            {"fields": ("title", "slug", "author", "category", "tags")},
        ),
        ("Content", {"fields": ("excerpt", "content", "featured_image")}),
        ("Publishing", {"fields": ("status", "published_at")}),
        (
            "Metadata",
            {
                "fields": ("views", "reading_time", "created_at", "updated_at"),
                "classes": ("collapse",),
            },
        ),
    )
