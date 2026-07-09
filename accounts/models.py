from django.db import models
from django.contrib.auth.models import AbstractUser
from django.db.models.signals import post_save
from django.dispatch import receiver

class User(AbstractUser):
    """
    Custom user model inheriting from Django's AbstractUser.
    We enforce unique emails as a best practice.
    """
    email = models.EmailField(unique=True)

    def __str__(self):
        return self.username


class Profile(models.Model):
    """
    Profile model containing additional information for each user.
    Linked in a 1-to-1 relationship with the custom User model.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    bio = models.TextField(max_length=500, blank=True, default='')

    def __str__(self):
        return f"{self.user.username}'s Profile"

    @property
    def get_avatar_url(self):
        """
        Returns the profile picture URL if set, otherwise returns
        the path to the default avatar in the static files directory.
        """
        if self.profile_picture and hasattr(self.profile_picture, 'url'):
            try:
                # Double check that the file exists on storage
                if self.profile_picture.url:
                    return self.profile_picture.url
            except ValueError:
                pass
        return '/static/images/default_avatar.png'


# Django Signals to automatically create a Profile when a User is created
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    # Ensure profile exists before trying to save (handles edge cases)
    if hasattr(instance, 'profile'):
        instance.profile.save()
    else:
        Profile.objects.create(user=instance)
