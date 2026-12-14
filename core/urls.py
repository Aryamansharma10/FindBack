
from django.urls import path
from . import views

urlpatterns = [

    # =====================================
    # HOME
    # =====================================

    path("", views.home, name="home"),

    # =====================================
    # AUTHENTICATION
    # =====================================

    path("register/", views.register, name="register"),
    path("login/", views.user_login, name="login"),
    path("logout/", views.user_logout, name="logout"),

    # =====================================
    # LOST ITEMS
    # =====================================

    path("report-lost/", views.report_lost, name="report_lost"),
    path("lost-items/", views.lost_items, name="lost_items"),

    path(
        "lost-item/<int:item_id>/",
        views.lost_item_detail,
        name="lost_item_detail"
    ),

    path(
        "lost-item/<int:item_id>/edit/",
        views.edit_lost_item,
        name="edit_lost_item"
    ),

    path(
        "lost-item/<int:item_id>/delete/",
        views.delete_lost_item,
        name="delete_lost_item"
    ),

    # =====================================
    # FOUND ITEMS
    # =====================================

    path("report-found/", views.report_found, name="report_found"),
    path("found-items/", views.found_items, name="found_items"),

    path(
        "found-item/<int:item_id>/",
        views.found_item_detail,
        name="found_item_detail"
    ),

    path(
        "found-item/<int:item_id>/edit/",
        views.edit_found_item,
        name="edit_found_item"
    ),

    path(
        "found-item/<int:item_id>/delete/",
        views.delete_found_item,
        name="delete_found_item"
    ),

    # =====================================
    # ITEM MATCHING
    # =====================================

    path("matches/", views.item_matches, name="matches"),

    # =====================================
    # CLAIMS
    # =====================================

    path(
        "claim/<int:found_item_id>/",
        views.submit_claim,
        name="submit_claim"
    ),

    path("my-claims/", views.my_claims, name="my_claims"),

    path(
        "received-claims/",
        views.received_claims,
        name="received_claims"
    ),

    path(
        "approve-claim/<int:claim_id>/",
        views.approve_claim,
        name="approve_claim"
    ),

    path(
        "reject-claim/<int:claim_id>/",
        views.reject_claim,
        name="reject_claim"
    ),

    # =====================================
    # COMPLETED / DONE ITEMS
    # =====================================

    path(
        "done-items/",
        views.done_items,
        name="done_items"
    ),

    path(
        "mark-received/<int:claim_id>/",
        views.mark_received,
        name="mark_received"
    ),

    # =====================================
    # NOTIFICATIONS
    # =====================================

    path(
        "notifications/",
        views.notification_list,
        name="notifications"
    ),

    # =====================================
    # PRIVATE CHAT SYSTEM
    # =====================================

    path(
        "conversations/",
        views.conversation_list,
        name="conversation_list"
    ),

    path(
        "chat/<int:conversation_id>/",
        views.chat_room,
        name="chat_room"
    ),

    # =====================================
    # AI CHATBOT
    # =====================================

    path("chatbot/", views.chatbot, name="chatbot"),

]
