from django.urls import path
from .views import (
    CartView, AddToCartView, RemoveFromCartView, CheckoutView,
    CreateOrderView, MyOrdersView, FarmerOrdersView, UpdateOrderStatusView,
    CreateRatingView, OrderRatingsView,
    OpenDisputeView, MyDisputesView, AdminDisputesView, ResolveDisputeView,
)

urlpatterns = [
    path('cart/', CartView.as_view()),
    path('cart/add/', AddToCartView.as_view()),
    path('cart/<int:pk>/', RemoveFromCartView.as_view()),
    path('checkout/', CheckoutView.as_view()),
    path('create/', CreateOrderView.as_view()),
    path('mine/', MyOrdersView.as_view()),
    path('farmer/', FarmerOrdersView.as_view()),
    path('<int:pk>/status/', UpdateOrderStatusView.as_view()),
    path('rate/', CreateRatingView.as_view()),
    path('ratings/<int:user_id>/', OrderRatingsView.as_view()),
    path('disputes/open/', OpenDisputeView.as_view()),
    path('disputes/mine/', MyDisputesView.as_view()),
    path('disputes/admin/', AdminDisputesView.as_view()),
    path('disputes/<int:pk>/resolve/', ResolveDisputeView.as_view()),
]