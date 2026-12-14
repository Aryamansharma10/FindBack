from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from .models import Claim, FoundItem, LostItem


# =====================================
# IMAGE VALIDATION
# =====================================

MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5 MB


def validate_image_size(image):
    if image.size > MAX_IMAGE_SIZE:
        raise forms.ValidationError(
            "Image size cannot exceed 5 MB."
        )


# =====================================
# LOST ITEM FORM
# =====================================

class LostItemForm(forms.ModelForm):

    image = forms.ImageField(
        required=False,
        validators=[validate_image_size]
    )

    class Meta:
        model = LostItem
        exclude = ["reporter", "status", "created_at"]

        widgets = {
            "date_lost": forms.DateInput(attrs={
                "type": "date",
                "class": "form-control"
            }),
        }


# =====================================
# EDIT LOST ITEM FORM
# =====================================

class EditLostItemForm(forms.ModelForm):

    image = forms.ImageField(
        required=False,
        validators=[validate_image_size]
    )

    class Meta:
        model = LostItem
        fields = [
            "item_name",
            "category",
            "colour",
            "description",
            "location",
            "date_lost",
            "image",
        ]

        widgets = {
            "date_lost": forms.DateInput(attrs={
                "type": "date",
                "class": "form-control"
            }),
        }


# =====================================
# FOUND ITEM FORM
# =====================================

class FoundItemForm(forms.ModelForm):

    image = forms.ImageField(
        required=False,
        validators=[validate_image_size]
    )

    class Meta:
        model = FoundItem
        exclude = ["finder", "status", "created_at"]

        widgets = {
            "date_found": forms.DateInput(attrs={
                "type": "date",
                "class": "form-control"
            }),
        }


# =====================================
# EDIT FOUND ITEM FORM
# =====================================

class EditFoundItemForm(forms.ModelForm):

    image = forms.ImageField(
        required=False,
        validators=[validate_image_size]
    )

    class Meta:
        model = FoundItem
        fields = [
            "item_name",
            "category",
            "colour",
            "description",
            "location",
            "date_found",
            "image",
        ]

        widgets = {
            "date_found": forms.DateInput(attrs={
                "type": "date",
                "class": "form-control"
            }),
        }


# =====================================
# CLAIM FORM
# =====================================

class ClaimForm(forms.ModelForm):

    class Meta:
        model = Claim
        fields = ["lost_item", "message"]

        widgets = {
            "lost_item": forms.Select(attrs={
                "class": "form-control"
            }),

            "message": forms.Textarea(attrs={
                "class": "form-control",
                "placeholder": "Explain why this item belongs to you...",
                "rows": 4
            }),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["lost_item"].queryset = LostItem.objects.filter(
            reporter=user
        ).exclude(
            status="returned"
        ).order_by("-created_at")

        self.fields["lost_item"].required = False

        self.fields["lost_item"].empty_label = (
            "Select your reported lost item"
        )


# =====================================
# REGISTRATION FORM
# =====================================

class RegistrationForm(UserCreationForm):

    email = forms.EmailField(required=True)

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ("username", "email")
