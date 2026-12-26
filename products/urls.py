from django.urls import path
from .views import (
    ProductListCreateView, MyProductsView, ProductDetailView,
    AdminProductListView, CategoryListView,
)

urlpatterns = [
    path('', ProductListCreateView.as_view()),
    path('mine/', MyProductsView.as_view()),
    path('categories/', CategoryListView.as_view()),
    path('admin/all/', AdminProductListView.as_view()),
    path('<int:pk>/', ProductDetailView.as_view()),
]