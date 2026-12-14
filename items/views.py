from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import Item
from .serializers import ItemSerializer


class ItemListCreateView(generics.ListCreateAPIView):

    serializer_class = ItemSerializer

    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        queryset = Item.objects.all().order_by('-created_at')

        # Filter by Lost or Found
        item_type = self.request.query_params.get('item_type')

        if item_type:
            queryset = queryset.filter(
                item_type=item_type.upper()
            )

        # Filter by Location
        location = self.request.query_params.get('location')

        if location:
            queryset = queryset.filter(
                location__icontains=location
            )

        # Filter by Category
        category = self.request.query_params.get('category')

        if category:
            queryset = queryset.filter(
                category__icontains=category
            )

        return queryset

    def perform_create(self, serializer):
        serializer.save(reported_by=self.request.user)

class ItemDetailView(generics.RetrieveAPIView):

    queryset = Item.objects.all()

    serializer_class = ItemSerializer

    permission_classes = [IsAuthenticated]