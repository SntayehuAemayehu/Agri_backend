from django.db import models
from django.conf import settings


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    icon = models.CharField(max_length=10, default='🌾')

    class Meta:
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.name


class Product(models.Model):
    CROP_CHOICES = (
        ('teff', 'Teff'), ('maize', 'Maize'), ('wheat', 'Wheat'),
        ('barley', 'Barley'), ('sorghum', 'Sorghum'), ('coffee', 'Coffee'),
        ('vegetables', 'Vegetables'), ('fruits', 'Fruits'), ('other', 'Other'),
    )
    STATUS_CHOICES = (
        ('pending', 'Pending Approval'),
        ('available', 'Available'),
        ('sold', 'Sold'),
        ('reserved', 'Reserved'),
        ('rejected', 'Rejected'),
    )
    farmer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='products')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    crop_type = models.CharField(max_length=20, choices=CROP_CHOICES)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    quantity_kg = models.DecimalField(max_digits=10, decimal_places=2)
    price_per_kg = models.DecimalField(max_digits=10, decimal_places=2)
    region = models.CharField(max_length=100)
    woreda = models.CharField(max_length=100)
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')
    views_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.farmer.username}"


class ProductPhoto(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(upload_to='products/extra/')
    created_at = models.DateTimeField(auto_now_add=True)