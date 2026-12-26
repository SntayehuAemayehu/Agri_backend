from rest_framework import generics, permissions
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.db.models import Q
from .models import Product, Category
from .serializers import ProductSerializer, CategorySerializer


class CategoryListView(generics.ListAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]


class ProductListCreateView(generics.ListCreateAPIView):
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_queryset(self):
        qs = Product.objects.filter(status='available').order_by('-created_at')
        q = self.request.query_params
        if crop := q.get('crop'):
            qs = qs.filter(crop_type=crop)
        if region := q.get('region'):
            qs = qs.filter(region__icontains=region)
        if min_price := q.get('min_price'):
            qs = qs.filter(price_per_kg__gte=min_price)
        if max_price := q.get('max_price'):
            qs = qs.filter(price_per_kg__lte=max_price)
        if min_qty := q.get('min_qty'):
            qs = qs.filter(quantity_kg__gte=min_qty)
        if search := q.get('search'):
            qs = qs.filter(Q(title__icontains=search) | Q(description__icontains=search))
        return qs

    def perform_create(self, serializer):
        serializer.save(farmer=self.request.user)

    def get_serializer_context(self):
        return {'request': self.request}


class MyProductsView(generics.ListAPIView):
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Product.objects.filter(farmer=self.request.user).order_by('-created_at')

    def get_serializer_context(self):
        return {'request': self.request}


class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = Product.objects.all()
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.views_count += 1
        instance.save()
        return super().retrieve(request, *args, **kwargs)

    def get_serializer_context(self):
        return {'request': self.request}


class AdminProductListView(generics.ListAPIView):
    queryset = Product.objects.all().order_by('-created_at')
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_serializer_context(self):
        return {'request': self.request}