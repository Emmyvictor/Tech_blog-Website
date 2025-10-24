from django.db import models
from django.contrib.auth.models import User
from PIL import Image


class Profile(models.Model):
    TECH_STACK_CHOICES = [
        ("frontend", "Frontend Developer"),
        ("backend", "Backend Developer"),
        ("fullstack", "Full Stack Developer"),
        ("mobile", "Mobile Developer"),
        ("devops", "DevOps Engineer"),
        ("data", "Data Scientist"),
        ("ml", "Machine Learning Engineer"),
        ("design", "UI/UX Designer"),
        ("other", "Other"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(max_length=500, blank=True)
    avatar = models.ImageField(upload_to="avatars/", default="default_avatar.png")
    cover_photo = models.ImageField(upload_to="covers/", blank=True, null=True)
    tech_stack = models.CharField(
        max_length=20, choices=TECH_STACK_CHOICES, default="other"
    )
    github_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    twitter_url = models.URLField(blank=True)
    website_url = models.URLField(blank=True)
    location = models.CharField(max_length=100, blank=True)
    followers = models.ManyToManyField(User, related_name="following", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} Profile"

    @property
    def follower_count(self):
        return self.followers.count()

    @property
    def following_count(self):
        return self.user.following.count()

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        # Resize avatar if it exists and is not the default
        if self.avatar and self.avatar.name != "default_avatar.png":
            try:
                img = Image.open(self.avatar.path)
                if img.height > 300 or img.width > 300:
                    output_size = (300, 300)
                    img.thumbnail(output_size)
                    img.save(self.avatar.path)
            except Exception:
                pass
