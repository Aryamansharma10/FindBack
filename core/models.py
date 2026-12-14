
from django.conf import settings
from django.db import models


# =====================================
# LOST ITEM MODEL
# =====================================

class LostItem(models.Model):

    STATUS_CHOICES = [
        ("open", "Open"),
        ("matched", "Possible Match"),
        ("returned", "Returned"),
    ]

    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="lost_items",
    )

    item_name = models.CharField(max_length=120)
    category = models.CharField(max_length=80)
    colour = models.CharField(max_length=50, blank=True)
    description = models.TextField()

    image = models.ImageField(
        upload_to="item_photos/",
        blank=True,
        null=True,
    )

    location = models.CharField(max_length=150)
    date_lost = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="open",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.item_name


# =====================================
# FOUND ITEM MODEL
# =====================================

class FoundItem(models.Model):

    STATUS_CHOICES = [
        ("available", "Available"),
        ("claimed", "Claimed"),
        ("returned", "Returned"),
    ]

    finder = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="found_items",
    )

    item_name = models.CharField(max_length=120)
    category = models.CharField(max_length=80)
    colour = models.CharField(max_length=50, blank=True)
    description = models.TextField()

    image = models.ImageField(
        upload_to="item_photos/",
        blank=True,
        null=True,
    )

    location = models.CharField(max_length=150)
    date_found = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="available",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.item_name


# =====================================
# CLAIM MODEL
# =====================================

class Claim(models.Model):

    STATUS_CHOICES = [
        ("pending", "Pending Review"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
        ("completed", "Completed"),
    ]

    claimant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="item_claims",
    )

    found_item = models.ForeignKey(
        FoundItem,
        on_delete=models.CASCADE,
        related_name="claims",
    )

    lost_item = models.ForeignKey(
        LostItem,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="related_claims",
    )

    message = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Claim #{self.id} - {self.found_item.item_name}"


# =====================================
# NOTIFICATION MODEL
# =====================================

class Notification(models.Model):

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )

    message = models.TextField()

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification for {self.recipient}"


# =====================================
# CHAT CONVERSATION MODEL
# =====================================

class Conversation(models.Model):

    claim = models.OneToOneField(
        Claim,
        on_delete=models.CASCADE,
        related_name="chat_conversation",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Chat for Claim #{self.claim.id}"

    @property
    def finder(self):
        return self.claim.found_item.finder

    @property
    def claimant(self):
        return self.claim.claimant


# =====================================
# CHAT MESSAGE MODEL
# =====================================

class Message(models.Model):

    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="messages",
    )

    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sent_chat_messages",
    )

    content = models.TextField()

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"Message from {self.sender}"
