from django.contrib.auth.models import User
from django.db import models


def profile_avatar_directory_path(instance: "Profile", filename: str) -> str:
    """Store avatars in a directory based on the related user's pk."""
    return f"users/user_{instance.user.pk}/avatars/{filename}"


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(max_length=500, blank=True)
    agreement_accepted = models.BooleanField(default=False)
    avatar = models.ImageField(
        null=True,
        blank=True,
        upload_to=profile_avatar_directory_path,
    )

    def __str__(self) -> str:
        return f"Profile of {self.user.username}"
