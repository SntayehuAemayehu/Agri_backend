from django.urls import path
from .views import (
    MyWalletView, RequestWithdrawalView, MyWithdrawalsView,
    AdminWithdrawalsView, ProcessWithdrawalView,
)

urlpatterns = [
    path('mine/', MyWalletView.as_view()),
    path('withdrawals/', MyWithdrawalsView.as_view()),
    path('withdrawals/request/', RequestWithdrawalView.as_view()),
    path('withdrawals/admin/', AdminWithdrawalsView.as_view()),
    path('withdrawals/<int:pk>/process/', ProcessWithdrawalView.as_view()),
]