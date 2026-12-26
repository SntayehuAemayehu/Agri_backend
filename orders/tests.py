
from rest_framework.test import APITestCase
from accounts.models import User
from products.models import Product
from wallet.models import Wallet

class SafetyTests(APITestCase):
    def setUp(self):
        self.f = User.objects.create_user('f', '0911', 'secret123')
        self.b = User.objects.create_user('b', '0922', 'secret123', role='buyer')
        self.p = Product.objects.create(farmer=self.f, title='Teff', quantity_kg=10, price_per_kg=100, region='Amhara', woreda='x')

    def test_stock_and_permissions(self):
        self.client.force_authenticate(self.b)
        add = lambda q: self.client.post('/api/orders/cart/add/', {'product': self.p.pk, 'quantity_kg': q})
        self.assertEqual(add(-5).status_code, 400)
        add(4)
        r = self.client.post('/api/orders/checkout/')
        self.assertEqual(r.status_code, 201, r.data)
        self.p.refresh_from_db()
        self.assertEqual(self.p.quantity_kg, 6)

    def test_no_negative_withdrawal(self):
        Wallet.objects.create(user=self.f, balance=50)
        self.client.force_authenticate(self.f)
        r = self.client.post('/api/wallet/withdrawals/request/', {'amount': -100, 'bank_account': 'x'})
        self.assertEqual(r.status_code, 400)