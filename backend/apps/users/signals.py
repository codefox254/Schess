"""
Signal handlers for the users app.
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import User, UserStatistics, UserPreferences


@receiver(post_save, sender=User)
def create_user_related_models(sender, instance, created, **kwargs):
    """
    Create related models when a new user is created.
    """
    if created:
        UserStatistics.objects.create(user=instance)
        UserPreferences.objects.create(user=instance)
