
from decimal import Decimal, InvalidOperation
from django.db import transaction
from rest_framework.exceptions import ValidationError
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from .models import Order, Rating, Dispute, Cart, CartItem
from .serializers import (
    OrderSerializer, RatingSerializer, DisputeSerializer,
    CartSerializer, CartItemSerializer,
)
from accounts.sms_service import (
    notify_farmer_new_order, notify_buyer_order_accepted, notify_buyer_payment_confirmed,
)


def positive(v):
    try: d=Decimal(str(v))
    except InvalidOperation: raise ValidationError({'error':'Invalid number'})
    if not d.is_finite() or d<=0: raise ValidationError({'error':'Must be greater than zero'})
    return d

def place_order(buyer, product_id, qty, **extra):
    """Reserve stock and create the order atomically."""
    from products.models import Product
    p=get_object_or_404(Product.objects.select_for_update(),pk=product_id)
    qty=positive(qty)
    if p.farmer==buyer: raise ValidationError({'error':'You cannot buy your own product'})
    if qty>p.quantity_kg: raise ValidationError({'error':f'Only {p.quantity_kg} kg left of {p.title}'})
    p.quantity_kg-=qty
    if p.quantity_kg==0: p.status='sold'
    p.save()
    return Order.objects.create(buyer=buyer,product=p,quantity_kg=qty,stock_reserved=True,**extra)

# ─── CART ───
class CartView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        return Response(CartSerializer(cart, context={'request': request}).data)


class AddToCartView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        product_id = request.data.get('product')
        qty = request.data.get('quantity_kg')
        if not product_id or not qty:
            return Response({'error': 'product and quantity_kg required'}, status=400)
        item, created = CartItem.objects.update_or_create(
            cart=cart, product_id=product_id,
            defaults={'quantity_kg': positive(qty)},
        )
        return Response(CartItemSerializer(item, context={'request': request}).data, status=201)


class RemoveFromCartView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, pk):
        try:
            cart = Cart.objects.get(user=request.user)
            item = CartItem.objects.get(pk=pk, cart=cart)
            item.delete()
            return Response({'message': 'Removed'})
        except (Cart.DoesNotExist, CartItem.DoesNotExist):
            return Response({'error': 'Not found'}, status=404)


class CheckoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        cart = get_object_or_404(Cart, user=request.user)
        if not cart.items.exists():
            return Response({'error': 'Cart is empty'}, status=400)
        orders = []
        with transaction.atomic():
            made = [place_order(request.user, i.product_id, i.quantity_kg) for i in cart.items.all()]
            cart.items.all().delete()
        for order in made:
            orders.append(OrderSerializer(order, context={'request': request}).data)
            try: notify_farmer_new_order(order)
            except Exception: pass
        return Response({'orders': orders}, status=201)


# ─── ORDERS ───
class CreateOrderView(generics.CreateAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        d = serializer.validated_data
        with transaction.atomic():
            order = place_order(self.request.user, d['product'].pk, d['quantity_kg'], message=d.get('message', ''))
        serializer.instance = order
        try: notify_farmer_new_order(order)
        except: pass

    def get_serializer_context(self):
        return {'request': self.request}


class MyOrdersView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(buyer=self.request.user).order_by('-created_at')

    def get_serializer_context(self):
        return {'request': self.request}


class FarmerOrdersView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(product__farmer=self.request.user).order_by('-created_at')

    def get_serializer_context(self):
        return {'request': self.request}


class UpdateOrderStatusView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    FLOW = {'pending': {'accepted','rejected','cancelled'}, 'accepted': {'shipped','completed','cancelled'}, 'shipped': {'completed'}}

    @transaction.atomic
    def patch(self, request, pk):
        order = get_object_or_404(Order.objects.select_for_update(), pk=pk)
        farmer = order.product.farmer == request.user
        buyer = order.buyer == request.user
        if not (farmer or buyer): return Response({'error': 'Not found'}, status=404)
        data, old = request.data, order.status
        new = data.get('status')
        if new:
            if new not in self.FLOW.get(old, ()) or not (farmer or (new == 'cancelled' and old == 'pending')):
                return Response({'error': f'Cannot change {old} to {new}'}, status=400)
            order.status = new
            if new in ('rejected','cancelled') and order.stock_reserved:
                p = order.product
                p.refresh_from_db()
                p.quantity_kg += order.quantity_kg
                if p.status == 'sold': p.status = p._meta.get_field('status').default
                p.save()
                order.stock_reserved = False
        pay = data.get('payment_status')
        if pay:
            ok = ((pay == 'buyer_marked_paid' and buyer and order.payment_status == 'unpaid') or
                  (pay == 'farmer_confirmed' and farmer and order.payment_status == 'buyer_marked_paid') or pay == 'disputed')
            if not ok: return Response({'error': 'Payment change not allowed'}, status=400)
            order.payment_status = pay
        delivery = data.get('delivery_status')
        if delivery:
            if not farmer or delivery not in dict(Order._meta.get_field('delivery_status').choices):
                return Response({'error': 'Delivery change not allowed'}, status=400)
            order.delivery_status = delivery
        if buyer and data.get('buyer_notes'): order.buyer_notes = data['buyer_notes']
        if farmer and data.get('farmer_notes'): order.farmer_notes = data['farmer_notes']
        order.save()
        if new == 'accepted': transaction.on_commit(lambda: notify_buyer_order_accepted(order), robust=True)
        if pay == 'farmer_confirmed': transaction.on_commit(lambda: notify_buyer_payment_confirmed(order), robust=True)
        return Response(OrderSerializer(order, context={'request': request}).data)

# ─── RATINGS ───
class CreateRatingView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        order_id = request.data.get('order')
        stars = request.data.get('stars')
        comment = request.data.get('comment', '')
        if not order_id or not stars:
            return Response({'error': 'order and stars required'}, status=400)
        order = get_object_or_404(Order, pk=order_id)
        if order.status != 'completed':
            return Response({'error': 'Order not completed'}, status=400)
        if request.user == order.buyer:
            ratee = order.product.farmer
        elif request.user == order.product.farmer:
            ratee = order.buyer
        else:
            return Response({'error': 'Not allowed'}, status=403)
        if Rating.objects.filter(order=order, rater=request.user).exists():
            return Response({'error': 'Already rated'}, status=400)
        rating = Rating.objects.create(
            order=order, rater=request.user, ratee=ratee,
            stars=max(1, min(5, int(positive(stars)))), comment=comment,
        )
        return Response(RatingSerializer(rating).data, status=201)


class OrderRatingsView(generics.ListAPIView):
    serializer_class = RatingSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return Rating.objects.filter(ratee_id=self.kwargs['user_id'])


# ─── DISPUTES ───
class OpenDisputeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        order_id = request.data.get('order')
        reason = request.data.get('reason', '')
        if not order_id or not reason:
            return Response({'error': 'order and reason required'}, status=400)
        order = get_object_or_404(Order, pk=order_id)
        if order.buyer != request.user and order.product.farmer != request.user:
            return Response({'error': 'Not allowed'}, status=403)
        dispute = Dispute.objects.create(order=order, opened_by=request.user, reason=reason)
        order.payment_status = 'disputed'
        order.save()
        return Response(DisputeSerializer(dispute).data, status=201)


class MyDisputesView(generics.ListAPIView):
    serializer_class = DisputeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Dispute.objects.filter(opened_by=self.request.user).order_by('-created_at')


class AdminDisputesView(generics.ListAPIView):
    queryset = Dispute.objects.all().order_by('-created_at')
    serializer_class = DisputeSerializer
    permission_classes = [permissions.IsAdminUser]


class ResolveDisputeView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def patch(self, request, pk):
        d = get_object_or_404(Dispute, pk=pk)
        d.status = request.data.get('status', 'closed')
        d.admin_response = request.data.get('admin_response', '')
        from django.utils import timezone
        d.resolved_at = timezone.now()
        d.save()
        return Response(DisputeSerializer(d).data)