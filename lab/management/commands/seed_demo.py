"""Creates demo users and made-up data. No real patient information."""
import random
from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.utils.crypto import get_random_string

from lab.models import Doctor, Expense, LabTest, Order, OrderItem, Patient

TESTS = [('Complete Blood Count (Hb)', 600, 'g/dL', '12 - 17'), ('Blood Sugar Fasting', 200, 'mg/dL', '70 - 100'),
         ('Serum Creatinine', 450, 'mg/dL', '0.6 - 1.3'), ('ALT (SGPT)', 450, 'U/L', '7 - 56'),
         ('Cholesterol Total', 500, 'mg/dL', 'below 200'), ('TSH', 1200, 'mIU/L', '0.4 - 4.0'),
         ('Uric Acid', 400, 'mg/dL', '3.5 - 7.2'), ('Vitamin D', 2500, 'ng/mL', '30 - 100')]


class Command(BaseCommand):
    help = 'Fill the database with demo users and made-up records.'

    def handle(self, *args, **options):
        if Patient.objects.exists():
            self.stdout.write('Data already present, nothing changed.')
            return
        rnd = random.Random(7)
        logins = []
        for username, staff in [('admin', True), ('reception', False)]:
            password = get_random_string(12)
            user, _ = User.objects.get_or_create(username=username, defaults={'is_staff': staff, 'is_superuser': staff})
            user.set_password(password)
            user.save()
            logins.append(f'{username}  {password}')
        (settings.BASE_DIR / 'demo_login.txt').write_text('\n'.join(logins) + '\n')
        tests = [LabTest.objects.create(name=n, price=p, unit=u, normal_range=r) for n, p, u, r in TESTS]
        doctors = [Doctor.objects.create(name=f'Dr. Demo {x}', commission_percent=c) for x, c in [('One', 10), ('Two', 15), ('Three', 20)]]
        for i in range(1, 26):
            patient = Patient.objects.create(name=f'Demo Patient {i:02d}', age=rnd.randint(5, 75), gender=rnd.choice('MF'))
            chosen = rnd.sample(tests, rnd.randint(1, 3))
            total = sum(t.price for t in chosen)
            doctor = rnd.choice(doctors + [None])
            order = Order.objects.create(patient=patient, doctor=doctor, date=timezone.now() - timedelta(days=rnd.randint(0, 12)),
                                         paid=total if i % 5 else total // 2,
                                         commission=Decimal(total) * doctor.commission_percent / 100 if doctor else 0)
            for t in chosen:
                OrderItem.objects.create(order=order, test=t, price=t.price,
                                         result='' if i % 6 == 0 else str(rnd.randint(40, 120) / 8))
        for title, amount in [('Reagents', 4500), ('Electricity bill', 3200), ('Stationery', 800)]:
            Expense.objects.create(title=title, amount=amount)
        self.stdout.write('Demo data created. Logins are in demo_login.txt')
