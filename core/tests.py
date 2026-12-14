from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase

from .models import (
    LostItem,
    FoundItem,
    Claim,
    Notification,
    Conversation,
    Message,
)


User = get_user_model()


class FindBackModelTests(TestCase):

    def setUp(self):
        self.finder = User.objects.create_user(
            username="finder",
            password="TestPass123!"
        )

        self.claimant = User.objects.create_user(
            username="claimant",
            password="TestPass123!"
        )

        self.lost_item = LostItem.objects.create(
            reporter=self.claimant,
            item_name="Black Wallet",
            category="Accessories",
            description="Black leather wallet",
            location="Indore",
            date_lost=date.today(),
        )

        self.found_item = FoundItem.objects.create(
            finder=self.finder,
            item_name="Black Wallet",
            category="Accessories",
            description="Found black wallet",
            location="Indore",
            date_found=date.today(),
        )

        self.claim = Claim.objects.create(
            claimant=self.claimant,
            found_item=self.found_item,
            lost_item=self.lost_item,
            message="This is my wallet."
        )

    def test_lost_item_creation(self):
        self.assertEqual(self.lost_item.status, "open")
        self.assertEqual(str(self.lost_item), "Black Wallet")

    def test_found_item_creation(self):
        self.assertEqual(self.found_item.status, "available")
        self.assertEqual(str(self.found_item), "Black Wallet")

    def test_claim_creation(self):
        self.assertEqual(self.claim.status, "pending")
        self.assertEqual(self.claim.claimant, self.claimant)

    def test_notification_creation(self):
        notification = Notification.objects.create(
            recipient=self.finder,
            message="New claim received."
        )

        self.assertFalse(notification.is_read)
        self.assertEqual(notification.recipient, self.finder)

    def test_conversation_creation(self):
        conversation = Conversation.objects.create(
            claim=self.claim
        )

        self.assertEqual(conversation.finder, self.finder)
        self.assertEqual(conversation.claimant, self.claimant)

    def test_message_creation(self):
        conversation = Conversation.objects.create(
            claim=self.claim
        )

        message = Message.objects.create(
            conversation=conversation,
            sender=self.claimant,
            content="Hello!"
        )

        self.assertFalse(message.is_read)
        self.assertEqual(str(message), "Message from claimant")