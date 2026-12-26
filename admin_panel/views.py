from django.shortcuts import render

# Create your views here.
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions
from django.db.models import Sum, Count
from django.utils import timezone
from datetime import timedelta
from accounts.models import User
from products.models import Product
from orders.models import Order, Dispute
from wallet.models import WithdrawalRequest


class AdminStatsView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        now = timezone.now()
        last_7d = now - timedelta(days=7)

        total_users = User.objects.count()
        total_farmers = User.objects.filter(role='farmer').count()
        total_buyers = User.objects.filter(role='buyer').count()
        total_transporters = User.objects.filter(role='transporter').count()
        total_products = Product.objects.count()
        available_products = Product.objects.filter(status='available').count()
        total_orders = Order.objects.count()
        pending_orders = Order.objects.filter(status='pending').count()
        completed_orders = Order.objects.filter(status='completed').count()
        total_revenue = Order.objects.filter(status='completed').aggregate(
            total=Sum('total_price'))['total'] or 0
        total_commission = Order.objects.filter(status='completed').aggregate(
            total=Sum('commission'))['total'] or 0
        new_users_7d = User.objects.filter(date_joined__gte=last_7d).count()
        new_orders_7d = Order.objects.filter(created_at__gte=last_7d).count()
        open_disputes = Dispute.objects.filter(status='open').count()
        pending_withdrawals = WithdrawalRequest.objects.filter(status='pending').count()

        # Sales chart data
        last_14_days = []
        for i in range(13, -1, -1):
            day = now - timedelta(days=i)
            count = Order.objects.filter(created_at__date=day.date()).count()
            last_14_days.append({'date': day.strftime('%Y-%m-%d'), 'orders': count})

        # Top crops
        top_crops = (Order.objects.values('product__crop_type')
                     .annotate(count=Count('id')).order_by('-count')[:5])

        return Response({
            'total_users': total_users,
            'total_farmers': total_farmers,
            'total_buyers': total_buyers,
            'total_transporters': total_transporters,
            'total_products': total_products,
            'available_products': available_products,
            'total_orders': total_orders,
            'pending_orders': pending_orders,
            'completed_orders': completed_orders,
            'total_revenue': float(total_revenue),
            'total_commission': float(total_commission),
            'new_users_7d': new_users_7d,
            'new_orders_7d': new_orders_7d,
            'open_disputes': open_disputes,
            'pending_withdrawals': pending_withdrawals,
            'last_14_days': last_14_days,
            'top_crops': list(top_crops),
        })