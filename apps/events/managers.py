from django.db import models


class PublishedEventManager(models.Manager):
    """Returns only published events."""

    def get_queryset(self):
        return super().get_queryset().filter(status="published")
