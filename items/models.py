from django.conf import settings
from django.db import models


class Item(models.Model):

    class ItemType(models.TextChoices):
        LOST = "LOST", "Lost"
        FOUND = "FOUND", "Found"

    class ItemStatus(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        CLAIMED = "CLAIMED", "Claimed"
        RETURNED = "RETURNED", "Returned"

    title = models.CharField(max_length=200)

    description = models.TextField()

    item_type = models.CharField(
        max_length=10,
        choices=ItemType.choices
    )

    category = models.CharField(max_length=100)

    location = models.CharField(max_length=200)

    date_lost_found = models.DateField()

    image = models.ImageField(
        upload_to="items/",
        blank=True,
        null=True
    )

    status = models.CharField(
        max_length=20,
        choices=ItemStatus.choices,
        default=ItemStatus.ACTIVE
    )

    reported_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reported_items"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.item_type})"