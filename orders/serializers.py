
from rest_framework import serializers
from .models import Order, Rating, Dispute, Cart, CartItem


class CartItemSerializer(serializers.ModelSerializer):
    product_title = serializers.CharField(source='product.title', read_only=True)
    product_price = serializers.DecimalField(source='product.price_per_kg', max_digits=10, decimal_places=2, read_only=True)
    product_image = serializers.SerializerMethodField()
    total = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = '__all__'
        read_only_fields = ['cart']

    def get_product_image(self, obj):
        if obj.product.image:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.product.image.url) if request else obj.product.image.url
        return None

    def get_total(self, obj):
        return float(obj.get_total())


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ['id', 'items', 'total']

    def get_total(self, obj):
        return sum(float(item.get_total()) for item in obj.items.all())


class OrderSerializer(serializers.ModelSerializer):
    product_title = serializers.CharField(source='product.title', read_only=True)
    product_image = serializers.SerializerMethodField()
    buyer_name = serializers.CharField(source='buyer.username', read_only=True)
    buyer_phone = serializers.CharField(source='buyer.phone', read_only=True)
    farmer_name = serializers.CharField(source='product.farmer.username', read_only=True)
    farmer_phone = serializers.CharField(source='product.farmer.phone', read_only=True)

    class Meta:
        model = Order
        fields = '__all__'
        read_only_fields = ['buyer', 'total_price', 'commission', 'order_number',
                            'status', 'payment_status', 'delivery_status', 'stock_reserved']

    def get_product_image(self, obj):
        if obj.product.image:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.product.image.url) if request else obj.product.image.url
        return None


class RatingSerializer(serializers.ModelSerializer):
    rater_name = serializers.CharField(source='rater.username', read_only=True)
    ratee_name = serializers.CharField(source='ratee.username', read_only=True)

    class Meta:
        model = Rating
        fields = '__all__'
        read_only_fields = ['rater']


class DisputeSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source='order.order_number', read_only=True)
    opened_by_name = serializers.CharField(source='opened_by.username', read_only=True)

    class Meta:
        model = Dispute
        fields = '__all__'
        read_only_fields = ['opened_by', 'status', 'admin_response', 'resolved_at']