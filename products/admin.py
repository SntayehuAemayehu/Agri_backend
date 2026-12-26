from django.contrib import admin
from .models import Product, Category, ProductPhoto


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('title', 'crop_type', 'quantity_kg', 'price_per_kg', 'region', 'status', 'farmer')
    list_filter = ('crop_type', 'status', 'region')
    search_fields = ('title', 'farmer__username')


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon')


@admin.register(ProductPhoto)
class ProductPhotoAdmin(admin.ModelAdmin):
    list_display = ('product', 'created_at')