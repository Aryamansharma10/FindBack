from rest_framework import serializers
from .models import Item


class ItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = Item

        fields = [
            'id',
            'title',
            'description',
            'item_type',
            'category',
            'location',
            'date_lost_found',
            'image',
            'status',
            'reported_by',
            'created_at'
        ]

        read_only_fields = [
            'id',
            'status',
            'reported_by',
            'created_at'
        ]