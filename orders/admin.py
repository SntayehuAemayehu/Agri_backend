from django.contrib import admin
from .models import Order, Rating, Dispute, Cart, CartItem


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'buyer', 'product', 'quantity_kg', 'total_price', 'status', 'payment_status')
    list_filter = ('status', 'payment_status', 'delivery_status')
    search_fields = ('order_number', 'buyer__username')


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ('order', 'rater', 'ratee', 'stars', 'created_at')
    list_filter = ('stars',)


@admin.register(Dispute)
class DisputeAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'opened_by', 'status', 'created_at')
    list_filter = ('status',)


admin.site.register(Cart)
admin.site.register(CartItem)