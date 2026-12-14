
import json
import logging

from django.conf import settings
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.db import IntegrityError, transaction
from django.db.models import Q, Count
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_protect

from google import genai

from .forms import (
    ClaimForm,
    FoundItemForm,
    EditFoundItemForm,
    LostItemForm,
    EditLostItemForm,
    RegistrationForm,
)

from .matching import find_matches

from .models import (
    Claim,
    FoundItem,
    LostItem,
    Notification,
    Conversation,
    Message,
)

logger = logging.getLogger(__name__)


# =====================================
# HOME - LIVE DASHBOARD STATISTICS
# =====================================

def home(request):

    lost_count = LostItem.objects.count()

    found_count = FoundItem.objects.count()

    returned_count = FoundItem.objects.filter(
        status="returned"
    ).count()

    context = {
        "lost_count": lost_count,
        "found_count": found_count,
        "returned_count": returned_count,
    }

    return render(
        request,
        "core/home.html",
        context
    )


# =====================================
# REGISTER
# =====================================

@csrf_protect
def register(request):

    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":

        form = RegistrationForm(request.POST)

        if form.is_valid():

            try:
                user = form.save()

                login(
                    request,
                    user,
                    backend="django.contrib.auth.backends.ModelBackend"
                )

                return redirect("home")

            except Exception:
                logger.exception("Registration failed")

                form.add_error(
                    None,
                    "Registration failed. Please try again."
                )

    else:
        form = RegistrationForm()

    return render(request, "core/register.html", {"form": form})


# =====================================
# LOGIN
# =====================================

@csrf_protect
def user_login(request):

    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":

        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():

            user = form.get_user()
            login(request, user)

            return redirect("home")

    else:
        form = AuthenticationForm()

    return render(request, "core/login.html", {"form": form})


# =====================================
# LOGOUT
# =====================================

@login_required
@require_POST
def user_logout(request):

    logout(request)

    return redirect("home")


# =====================================
# REPORT LOST ITEM
# =====================================

@login_required
@csrf_protect
def report_lost(request):

    if request.method == "POST":

        form = LostItemForm(request.POST, request.FILES)

        if form.is_valid():

            lost_item = form.save(commit=False)
            lost_item.reporter = request.user
            lost_item.save()

            return redirect("home")

    else:
        form = LostItemForm()

    return render(request, "core/report_lost.html", {"form": form})


# =====================================
# LOST ITEMS
# =====================================

def lost_items(request):

    items = LostItem.objects.exclude(
        status="returned"
    ).order_by("-created_at")

    return render(request, "core/lost_items.html", {"items": items})


# =====================================
# LOST ITEM DETAILS
# =====================================

def lost_item_detail(request, item_id):

    item = get_object_or_404(LostItem, pk=item_id)

    return render(
        request,
        "core/lost_item_detail.html",
        {"item": item}
    )


# =====================================
# EDIT LOST ITEM
# =====================================

@login_required
@csrf_protect
def edit_lost_item(request, item_id):

    item = get_object_or_404(
        LostItem,
        pk=item_id,
        reporter=request.user
    )

    if request.method == "POST":

        form = EditLostItemForm(
            request.POST,
            request.FILES,
            instance=item
        )

        if form.is_valid():

            form.save()

            return redirect("lost_item_detail", item_id=item.id)

    else:
        form = EditLostItemForm(instance=item)

    return render(
        request,
        "core/edit_lost_item.html",
        {"form": form, "item": item}
    )


# =====================================
# DELETE LOST ITEM
# =====================================

@login_required
@require_POST
@csrf_protect
def delete_lost_item(request, item_id):

    item = get_object_or_404(
        LostItem,
        pk=item_id,
        reporter=request.user
    )

    item.delete()

    return redirect("lost_items")


# =====================================
# REPORT FOUND ITEM
# =====================================

@login_required
@csrf_protect
def report_found(request):

    if request.method == "POST":

        form = FoundItemForm(request.POST, request.FILES)

        if form.is_valid():

            found_item = form.save(commit=False)
            found_item.finder = request.user
            found_item.save()

            return redirect("home")

    else:
        form = FoundItemForm()

    return render(request, "core/report_found.html", {"form": form})


# =====================================
# FOUND ITEMS
# =====================================

def found_items(request):

    items = FoundItem.objects.exclude(
        status="returned"
    ).order_by("-created_at")

    return render(request, "core/found_items.html", {"items": items})


# =====================================
# FOUND ITEM DETAILS
# =====================================

def found_item_detail(request, item_id):

    item = get_object_or_404(FoundItem, pk=item_id)

    return render(
        request,
        "core/found_item_detail.html",
        {"item": item}
    )


# =====================================
# EDIT FOUND ITEM
# =====================================

@login_required
@csrf_protect
def edit_found_item(request, item_id):

    item = get_object_or_404(
        FoundItem,
        pk=item_id,
        finder=request.user
    )

    if request.method == "POST":

        form = EditFoundItemForm(
            request.POST,
            request.FILES,
            instance=item
        )

        if form.is_valid():

            form.save()

            return redirect("found_item_detail", item_id=item.id)

    else:
        form = EditFoundItemForm(instance=item)

    return render(
        request,
        "core/edit_found_item.html",
        {"form": form, "item": item}
    )


# =====================================
# DELETE FOUND ITEM
# =====================================

@login_required
@require_POST
@csrf_protect
def delete_found_item(request, item_id):

    item = get_object_or_404(
        FoundItem,
        pk=item_id,
        finder=request.user
    )

    item.delete()

    return redirect("found_items")


# =====================================
# ITEM MATCHING
# =====================================

@login_required
def item_matches(request):

    lost_items = LostItem.objects.exclude(
        status="returned"
    )

    found_items = FoundItem.objects.filter(
        status="available"
    )

    matches = find_matches(
        lost_items,
        found_items
    )

    for match in matches:

        lost_item = match["lost_item"]
        found_item = match["found_item"]

        message = (
            f"Possible match: lost item "
            f"'{lost_item.item_name}' and found item "
            f"'{found_item.item_name}'."
        )

        recipients = {
            lost_item.reporter_id: lost_item.reporter,
            found_item.finder_id: found_item.finder,
        }

        for recipient in recipients.values():

            Notification.objects.get_or_create(
                recipient=recipient,
                message=message
            )

    return render(
        request,
        "core/matches.html",
        {"matches": matches}
    )


# =====================================
# SUBMIT CLAIM
# =====================================

@login_required
@csrf_protect
def submit_claim(request, found_item_id):

    found_item = get_object_or_404(
        FoundItem,
        pk=found_item_id
    )

    if found_item.finder_id == request.user.id:
        return redirect("found_items")

    if request.method == "POST":

        form = ClaimForm(request.POST, user=request.user)

        if form.is_valid():

            try:
                with transaction.atomic():

                    locked_item = get_object_or_404(
                        FoundItem.objects.select_for_update(),
                        pk=found_item_id
                    )

                    if locked_item.status != "available":
                        return redirect("found_items")

                    if locked_item.finder_id == request.user.id:
                        return redirect("found_items")

                    existing_claim = Claim.objects.filter(
                        claimant=request.user,
                        found_item=locked_item
                    ).exists()

                    if existing_claim:
                        return redirect("my_claims")

                    claim = form.save(commit=False)
                    claim.claimant = request.user
                    claim.found_item = locked_item
                    claim.save()

                    Notification.objects.create(
                        recipient=locked_item.finder,
                        message=(
                            f"A claim was submitted for "
                            f"{locked_item.item_name}."
                        )
                    )

                return redirect("my_claims")

            except IntegrityError:

                logger.warning(
                    "Claim submission failed for user %s",
                    request.user.id
                )

                return redirect("my_claims")

    else:

        if found_item.status != "available":
            return redirect("found_items")

        form = ClaimForm(user=request.user)

    return render(
        request,
        "core/claim_item.html",
        {"form": form, "found_item": found_item}
    )


# =====================================
# APPROVE CLAIM + AUTOMATIC CHAT
# =====================================

@login_required
@require_POST
@csrf_protect
def approve_claim(request, claim_id):

    claim = get_object_or_404(
        Claim,
        pk=claim_id,
        found_item__finder=request.user
    )

    try:
        with transaction.atomic():

            found_item = get_object_or_404(
                FoundItem.objects.select_for_update(),
                pk=claim.found_item_id,
                finder=request.user
            )

            claim = get_object_or_404(
                Claim.objects.select_for_update(),
                pk=claim_id,
                found_item=found_item
            )

            if claim.status != "pending":
                return redirect("received_claims")

            if found_item.status != "available":
                return redirect("received_claims")

            claim.status = "approved"
            claim.save(update_fields=["status"])

            found_item.status = "claimed"
            found_item.save(update_fields=["status"])

            conversation, created = Conversation.objects.get_or_create(
                claim=claim
            )

            other_claims = Claim.objects.select_for_update().filter(
                found_item=found_item,
                status="pending"
            ).exclude(pk=claim.pk)

            for other_claim in other_claims:

                other_claim.status = "rejected"
                other_claim.save(update_fields=["status"])

                Notification.objects.create(
                    recipient=other_claim.claimant,
                    message=(
                        f"Your claim for {found_item.item_name} "
                        "was rejected because another claim was approved."
                    )
                )

            Notification.objects.create(
                recipient=claim.claimant,
                message=(
                    f"Your claim for {found_item.item_name} "
                    "has been approved. You can now chat with the finder."
                )
            )

            Notification.objects.create(
                recipient=found_item.finder,
                message=(
                    f"You approved a claim for {found_item.item_name}. "
                    "You can now chat with the claimant."
                )
            )

    except IntegrityError:

        logger.exception(
            "Claim approval failed for claim %s",
            claim_id
        )

        return redirect("received_claims")

    return redirect("chat_room", conversation_id=conversation.id)


# =====================================
# REJECT CLAIM
# =====================================

@login_required
@require_POST
@csrf_protect
def reject_claim(request, claim_id):

    claim = get_object_or_404(
        Claim,
        pk=claim_id,
        found_item__finder=request.user
    )

    try:
        with transaction.atomic():

            found_item = get_object_or_404(
                FoundItem.objects.select_for_update(),
                pk=claim.found_item_id,
                finder=request.user
            )

            claim = get_object_or_404(
                Claim.objects.select_for_update(),
                pk=claim_id,
                found_item=found_item
            )

            if claim.status != "pending":
                return redirect("received_claims")

            claim.status = "rejected"
            claim.save(update_fields=["status"])

            Notification.objects.create(
                recipient=claim.claimant,
                message=(
                    f"Your claim for {found_item.item_name} "
                    "has been rejected."
                )
            )

    except IntegrityError:

        logger.exception(
            "Claim rejection failed for claim %s",
            claim_id
        )

        return redirect("received_claims")

    return redirect("received_claims")


# =====================================
# RECEIVED CLAIMS
# =====================================

@login_required
def received_claims(request):

    claims = Claim.objects.filter(
        found_item__finder=request.user
    ).select_related(
        "claimant",
        "found_item",
        "lost_item"
    ).order_by("-created_at")

    return render(
        request,
        "core/received_claims.html",
        {"claims": claims}
    )


# =====================================
# MARK ITEM AS RECEIVED
# =====================================

@login_required
@require_POST
@csrf_protect
def mark_received(request, claim_id):

    try:
        with transaction.atomic():

            claim = get_object_or_404(
                Claim.objects.select_for_update(),
                pk=claim_id,
                claimant=request.user
            )

            found_item = get_object_or_404(
                FoundItem.objects.select_for_update(),
                pk=claim.found_item_id
            )

            if claim.status != "approved":
                return redirect("my_claims")

            if found_item.status != "claimed":
                return redirect("my_claims")

            found_item.status = "returned"
            found_item.save(update_fields=["status"])

            if claim.lost_item_id:

                lost_item = LostItem.objects.select_for_update().filter(
                    pk=claim.lost_item_id,
                    reporter=request.user
                ).first()

                if lost_item:
                    lost_item.status = "returned"
                    lost_item.save(update_fields=["status"])

            claim.status = "completed"
            claim.save(update_fields=["status"])

            Notification.objects.create(
                recipient=found_item.finder,
                message=(
                    f"The claimant has confirmed receiving "
                    f"{found_item.item_name}. The claim is now completed."
                )
            )

    except IntegrityError:

        logger.exception(
            "Return confirmation failed for claim %s",
            claim_id
        )

        return redirect("my_claims")

    return redirect("my_claims")


# =====================================
# DONE ITEMS
# =====================================

@login_required
def done_items(request):

    lost_items = LostItem.objects.filter(
        reporter=request.user,
        status="returned"
    ).order_by("-created_at")

    found_items = FoundItem.objects.filter(
        status="returned"
    ).filter(
        Q(finder=request.user) |
        Q(claims__claimant=request.user, claims__status="completed")
    ).distinct().order_by("-created_at")

    return render(
        request,
        "core/done_items.html",
        {
            "lost_items": lost_items,
            "found_items": found_items,
        }
    )


# =====================================
# NOTIFICATIONS
# =====================================

@login_required
def notification_list(request):

    notifications = list(
        request.user.notifications.all().order_by("-created_at")
    )

    request.user.notifications.filter(
        is_read=False
    ).update(is_read=True)

    return render(
        request,
        "core/notifications.html",
        {"notifications": notifications}
    )


# =====================================
# MY CLAIMS
# =====================================

@login_required
def my_claims(request):

    claims = Claim.objects.filter(
        claimant=request.user
    ).select_related(
        "found_item",
        "lost_item"
    ).order_by("-created_at")

    return render(
        request,
        "core/my_claims.html",
        {"claims": claims}
    )


# =====================================
# CONVERSATION LIST
# =====================================

@login_required
def conversation_list(request):

    conversations = Conversation.objects.filter(
        claim__status__in=["approved", "completed"]
    ).filter(
        Q(claim__claimant=request.user) |
        Q(claim__found_item__finder=request.user)
    ).select_related(
        "claim",
        "claim__found_item",
        "claim__claimant",
        "claim__found_item__finder"
    ).order_by("-updated_at")

    return render(
        request,
        "core/conversation_list.html",
        {"conversations": conversations}
    )


# =====================================
# PRIVATE CHAT ROOM
# =====================================

@login_required
@csrf_protect
def chat_room(request, conversation_id):

    conversation = get_object_or_404(
        Conversation.objects.select_related(
            "claim",
            "claim__claimant",
            "claim__found_item",
            "claim__found_item__finder"
        ),
        pk=conversation_id,
        claim__status__in=["approved", "completed"]
    )

    claimant = conversation.claim.claimant
    finder = conversation.claim.found_item.finder

    if request.user.id == claimant.id:
        other_user = finder

    elif request.user.id == finder.id:
        other_user = claimant

    else:
        return redirect("conversation_list")

    if request.method == "POST":

        message_text = request.POST.get("content", "").strip()

        if not message_text or len(message_text) > 2000:
            return redirect(
                "chat_room",
                conversation_id=conversation.id
            )

        Message.objects.create(
            conversation=conversation,
            sender=request.user,
            content=message_text
        )

        conversation.save(update_fields=["updated_at"])

        return redirect(
            "chat_room",
            conversation_id=conversation.id
        )

    messages = conversation.messages.select_related(
        "sender"
    ).order_by("created_at")

    messages.filter(
        is_read=False
    ).exclude(
        sender=request.user
    ).update(is_read=True)

    return render(
        request,
        "core/chat_room.html",
        {
            "conversation": conversation,
            "messages": messages,
            "other_user": other_user,
        }
    )


# =====================================
# FINDBACK GEMINI AI CHATBOT
# =====================================

@login_required
@require_POST
@csrf_protect
def chatbot(request):

    if len(request.body) > 10000:
        return JsonResponse(
            {"error": "Request is too large."},
            status=413
        )

    try:
        body = json.loads(request.body)

    except (json.JSONDecodeError, UnicodeDecodeError):

        return JsonResponse(
            {"error": "Invalid request format."},
            status=400
        )

    if not isinstance(body, dict):

        return JsonResponse(
            {"error": "Invalid request format."},
            status=400
        )

    message = body.get("message", "")

    if not isinstance(message, str):

        return JsonResponse(
            {"error": "Invalid message."},
            status=400
        )

    message = message.strip()

    if not message:

        return JsonResponse(
            {"error": "Please enter a message."},
            status=400
        )

    if len(message) > 2000:

        return JsonResponse(
            {"error": "Message is too long."},
            status=400
        )

    api_key = getattr(settings, "GEMINI_API_KEY", "")

    model_name = getattr(
        settings,
        "GEMINI_MODEL",
        "gemini-2.0-flash"
    )

    if not api_key:

        logger.error("GEMINI_API_KEY is missing.")

        return JsonResponse(
            {"error": "Gemini API is not configured."},
            status=503
        )

    try:

        client = genai.Client(api_key=api_key)

        prompt = f"""
You are FindBack AI, the official assistant
of a campus Lost and Found website.

Your role:

1. Help students use FindBack.
2. Explain how to report lost items.
3. Explain how to report found items.
4. Guide students through claiming items.
5. Explain item matching.
6. Explain notifications and accounts.
7. Answer in simple English or Hinglish.
8. Keep answers short, clear and helpful.

Rules:

- Focus on FindBack and campus lost-and-found.
- Never claim to access the actual database.
- Never invent lost or found item matches.
- Never reveal private user information.
- Never request passwords or OTPs.
- Guide students to the official claim process.
- Politely redirect unrelated questions.

Student message:
{message}
"""

        response = client.models.generate_content(
            model=model_name,
            contents=prompt
        )

        reply = (response.text or "").strip()

        if not reply:

            logger.error("Gemini returned empty response.")

            return JsonResponse(
                {"error": "AI returned an empty response."},
                status=502
            )

        return JsonResponse({"reply": reply})

    except Exception:

        logger.exception("FINDBACK GEMINI CHATBOT ERROR")

        return JsonResponse(
            {"error": "AI service failed. Please try again later."},
            status=502
        )
