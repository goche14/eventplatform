from django.core.cache import cache
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Event, Registration


@receiver([post_save, post_delete], sender=Event)
def invalidate_event_cache(sender, instance, **kwargs):
    cache.delete("event_stats")


@receiver([post_save, post_delete], sender=Registration)
def invalidate_registration_cache(sender, instance, **kwargs):
    cache.delete("event_stats")


@receiver(post_save, sender=Registration)
def trigger_registration_confirmation_email(sender, instance, created, **kwargs):
    if created:
        from apps.notifications.tasks import send_registration_confirmation_email
        send_registration_confirmation_email.delay(instance.id)
