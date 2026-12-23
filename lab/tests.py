from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils.crypto import get_random_string

from .models import Doctor, LabTest, Order, Patient


class LabFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('reception', password=get_random_string(16))
        self.admin = User.objects.create_user('boss', password=get_random_string(16), is_staff=True)
        self.patient = Patient.objects.create(name='Test Patient', age=30, gender='M')
        self.doctor = Doctor.objects.create(name='Dr. Test', commission_percent=10)
        self.cbc = LabTest.objects.create(name='CBC', price=600)
        self.sugar = LabTest.objects.create(name='Sugar', price=200)

    def make_order(self, **extra):
        data = {'patient': self.patient.pk, 'doctor': self.doctor.pk, 'discount': 100, 'paid': 500,
                'tests': [self.cbc.pk, self.sugar.pk], **extra}
        return self.client.post(reverse('order_new'), data)

    def test_login_required(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)
        self.assertEqual(self.client.get(response.url).status_code, 200)

    def test_bill_totals_and_commission(self):
        self.client.force_login(self.user)
        self.make_order()
        order = Order.objects.get()
        self.assertEqual((order.subtotal, order.total, order.due), (800, 700, 200))
        self.assertEqual(order.commission, Decimal('70.00'))

    def test_old_bill_keeps_old_price(self):
        self.client.force_login(self.user)
        self.make_order()
        self.cbc.price = 900
        self.cbc.save()
        self.assertEqual(Order.objects.get().subtotal, 800)

    def test_cannot_pay_more_than_bill(self):
        self.client.force_login(self.user)
        response = self.make_order(paid=5000)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Order.objects.count(), 0)

    def test_results_complete_the_order(self):
        self.client.force_login(self.user)
        self.make_order()
        order = Order.objects.get()
        self.assertFalse(order.completed)
        self.client.post(reverse('results', args=[order.pk]), {f'result_{i.pk}': '12' for i in order.items.all()})
        self.assertTrue(Order.objects.get().completed)
        self.assertContains(self.client.get(reverse('report', args=[order.pk])), 'CBC')

    def test_reception_cannot_open_accounts(self):
        self.client.force_login(self.user)
        for name in ['accounts', 'expenses', 'tests', 'doctors']:
            self.assertEqual(self.client.get(reverse(name)).status_code, 403, name)

    def test_every_page_opens_for_admin(self):
        self.client.force_login(self.admin)
        self.make_order()
        order = Order.objects.get()
        for name in ['dashboard', 'patients', 'patient_new', 'orders', 'order_new', 'tests', 'test_new',
                     'doctors', 'doctor_new', 'expenses', 'accounts']:
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)
        for name in ['bill', 'results', 'report']:
            self.assertEqual(self.client.get(reverse(name, args=[order.pk])).status_code, 200, name)
