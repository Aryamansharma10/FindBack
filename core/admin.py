from django.contrib import admin

from .models import Claim, FoundItem, LostItem, Notification


@admin.register(LostItem)
class LostItemAdmin(admin.ModelAdmin):
    list_display = ("item_name", "category", "location", "status", "date_lost")
    list_filter = ("status", "category")
    search_fields = ("item_name", "description", "location")


@admin.register(FoundItem)
class FoundItemAdmin(admin.ModelAdmin):
    list_display = ("item_name", "category", "location", "status", "date_found")
    list_filter = ("status", "category")
    search_fields = ("item_name", "description", "location")


@admin.register(Claim)
class ClaimAdmin(admin.ModelAdmin):
    list_display = ("found_item", "claimant", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("found_item__item_name", "claimant__username", "message")

    def save_model(self, request, obj, form, change):
        old_status = None

        if change:
            old_status = Claim.objects.get(pk=obj.pk).status

        super().save_model(request, obj, form, change)

        if change and old_status != obj.status:
            Notification.objects.create(
                recipient=obj.claimant,
                message=(
                    f"Your claim for {obj.found_item.item_name} "
                    f"is now {obj.get_status_display()}."
                ),
            )

            if obj.status == "approved":
                obj.found_item.status = "claimed"
                obj.found_item.save(update_fields=["status"])


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("recipient", "message", "is_read", "created_at")
    list_filter = ("is_read", "created_at")
    search_fields = ("recipient__username", "message")