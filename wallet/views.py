
from decimal import Decimal, InvalidOperation
from django.db import transaction
from rest_framework.exceptions import ValidationError
from django.shortcuts import render

# Create your views here.
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from django.utils import timezone
from .models import Wallet, WalletTransaction, WithdrawalRequest
from .serializers import WalletSerializer, WithdrawalRequestSerializer


def positive(v):
    try: d=Decimal(str(v))
    except InvalidOperation: raise ValidationError({'error':'Invalid number'})
    if not d.is_finite() or d<=0: raise ValidationError({'error':'Must be greater than zero'})
    return d

class MyWalletView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        wallet, _ = Wallet.objects.get_or_create(user=request.user)
        return Response(WalletSerializer(wallet).data)


class RequestWithdrawalView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        amount, bank = request.data.get('amount'), request.data.get('bank_account')
        if not amount or not bank:
            return Response({'error': 'amount and bank_account required'}, status=400)
        amount = positive(amount)
        Wallet.objects.get_or_create(user=request.user)
        wallet = Wallet.objects.select_for_update().get(user=request.user)
        held = sum(x.amount for x in WithdrawalRequest.objects.filter(user=request.user, status__in=['pending','approved']))
        if amount > wallet.balance - held:
            return Response({'error': 'Insufficient balance'}, status=400)
        wr = WithdrawalRequest.objects.create(user=request.user, amount=amount, bank_account=bank)
        return Response(WithdrawalRequestSerializer(wr).data, status=201)

class MyWithdrawalsView(generics.ListAPIView):
    serializer_class = WithdrawalRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return WithdrawalRequest.objects.filter(user=self.request.user)


class AdminWithdrawalsView(generics.ListAPIView):
    queryset = WithdrawalRequest.objects.all().order_by('-created_at')
    serializer_class = WithdrawalRequestSerializer
    permission_classes = [permissions.IsAdminUser]


class ProcessWithdrawalView(APIView):
    permission_classes = [permissions.IsAdminUser]

    @transaction.atomic
    def patch(self, request, pk):
        wr = get_object_or_404(WithdrawalRequest.objects.select_for_update(), pk=pk)
        new = request.data.get('status')
        if new not in {'pending': ['approved','rejected','paid'], 'approved': ['paid','rejected']}.get(wr.status, []):
            return Response({'error': f'Cannot change {wr.status} to {new}'}, status=400)
        if new == 'paid':
            wallet = Wallet.objects.select_for_update().get(user=wr.user)
            if wallet.balance < wr.amount: return Response({'error': 'Insufficient balance'}, status=400)
            wallet.balance -= wr.amount
            wallet.save()
            WalletTransaction.objects.create(wallet=wallet, amount=wr.amount, transaction_type='withdrawal', description=f'Withdrawal #{wr.id}')
        wr.status, wr.admin_note, wr.processed_at = new, request.data.get('admin_note', ''), timezone.now()
        wr.save()
        return Response(WithdrawalRequestSerializer(wr).data)