
from decimal import Decimal
from django.db import models
from django.conf import settings
from products.models import Product


class Cart(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Cart of {self.user.username}"


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity_kg = models.DecimalField(max_digits=10, decimal_places=2)
    added_at = models.DateTimeField(auto_now_add=True)

    def get_total(self):
        return self.quantity_kg * self.product.price_per_kg


class Order(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'), ('accepted', 'Accepted'), ('rejected', 'Rejected'),
        ('shipped', 'Shipped'), ('completed', 'Completed'), ('cancelled', 'Cancelled'),
    )
    PAYMENT_STATUS_CHOICES = (
        ('unpaid', 'Unpaid'), ('buyer_marked_paid', 'Buyer Marked Paid'),
        ('farmer_confirmed', 'Farmer Confirmed'), ('disputed', 'Disputed'),
    )
    DELIVERY_STATUS_CHOICES = (
        ('not_started', 'Not Started'), ('requested', 'Transport Requested'),
        ('in_transit', 'In Transit'), ('delivered', 'Delivered'),
    )
    order_number = models.CharField(max_length=20, unique=True, blank=True)
    buyer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='orders')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='orders')
    quantity_kg = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=12, decimal_places=2)
    commission = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='unpaid')
    delivery_status = models.CharField(max_length=20, choices=DELIVERY_STATUS_CHOICES, default='not_started')
    message = models.TextField(blank=True)
    stock_reserved = models.BooleanField(default=False)
    buyer_notes = models.TextField(blank=True)
    farmer_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        self.total_price = self.quantity_kg * self.product.price_per_kg
        try:
            from settings_app.models import SystemSetting
            rate_str = SystemSetting.get('commission_rate', '3')
            rate = Decimal(rate_str) / Decimal('100')
        except Exception:
            rate = Decimal('0.03')
        self.commission = self.total_price * rate
        if not self.order_number:
            import uuid
            self.order_number = 'AGL-' + uuid.uuid4().hex[:12].upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.order_number} - {self.product.title}"


class Rating(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='ratings')
    rater = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='given_ratings')
    ratee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='received_ratings')
    stars = models.IntegerField()
    comment = models.TextField(blank=True)
    seller_response = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('order', 'rater')

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new:
            self.ratee.total_ratings += 1
            self.ratee.rating_sum += self.stars
            self.ratee.save()


class Dispute(models.Model):
    STATUS_CHOICES = (
        ('open', 'Open'), ('under_review', 'Under Review'),
        ('resolved_buyer', 'Resolved for Buyer'),
        ('resolved_farmer', 'Resolved for Farmer'),
        ('closed', 'Closed'),
    )
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='disputes')
    opened_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    admin_response = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Dispute #{self.id} on {self.order.order_number}"