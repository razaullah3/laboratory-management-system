from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

money = dict(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0'))])


class Patient(models.Model):
    name = models.CharField(max_length=100)
    age = models.PositiveSmallIntegerField(validators=[MaxValueValidator(130)])
    gender = models.CharField(max_length=1, choices=[('M', 'Male'), ('F', 'Female'), ('O', 'Other')])
    phone = models.CharField(max_length=20, blank=True)
    address = models.CharField(max_length=200, blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']

    def __str__(self):
        return f'{self.name} (MR-{self.pk:05d})' if self.pk else self.name


class Doctor(models.Model):
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20, blank=True)
    commission_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0,
                                             validators=[MinValueValidator(Decimal('0')), MaxValueValidator(Decimal('100'))])

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class LabTest(models.Model):
    name = models.CharField(max_length=100, unique=True)
    price = models.DecimalField(**money)
    unit = models.CharField(max_length=30, blank=True)
    normal_range = models.CharField(max_length=60, blank=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.name} - Rs {self.price:.0f}'


class Order(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.PROTECT, related_name='orders')
    doctor = models.ForeignKey(Doctor, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
    date = models.DateTimeField(default=timezone.now)
    discount = models.DecimalField(default=0, **money)
    paid = models.DecimalField(default=0, **money)
    # copied from the doctor when the bill is made, so later rate changes do not rewrite old bills
    commission = models.DecimalField(default=0, **money)

    class Meta:
        ordering = ['-date']

    @property
    def subtotal(self):
        return sum((i.price for i in self.items.all()), Decimal('0'))

    @property
    def total(self):
        return self.subtotal - self.discount

    @property
    def due(self):
        return self.total - self.paid

    @property
    def completed(self):
        items = self.items.all()
        return bool(items) and all(i.result for i in items)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    test = models.ForeignKey(LabTest, on_delete=models.PROTECT)
    price = models.DecimalField(**money)
    result = models.CharField(max_length=100, blank=True)


class Expense(models.Model):
    title = models.CharField(max_length=120)
    amount = models.DecimalField(**money)
    date = models.DateField(default=timezone.localdate)

    class Meta:
        ordering = ['-date', '-id']

    def __str__(self):
        return self.title
