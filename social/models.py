from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError

class Follow(models.Model):
    """
    Follow model tracking user subscriptions.
    follower: the user who initiates the follow action.
    following: the user being followed.
    """
    follower = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='following_relations'
    )
    following = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='follower_relations'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['follower', 'following'], name='unique_follow_relation')
        ]

    def clean(self):
        """
        Custom validation to prevent a user from following themselves.
        """
        if self.follower == self.following:
            raise ValidationError("You cannot follow yourself.")

    def save(self, *args, **kwargs):
        """
        Override save to run the custom validation before writing to DB.
        """
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.follower.username} followed {self.following.username}"
