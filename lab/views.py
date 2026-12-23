from decimal import Decimal
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from . import forms
from .models import Doctor, Expense, LabTest, Order, OrderItem, Patient


def admin_only(view):
    """Money and price settings are for the lab administrator (staff users) only."""
    @wraps(view)
    @login_required
    def inner(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return inner


def _orders():
    return Order.objects.select_related('patient', 'doctor').prefetch_related('items__test')


@login_required
def dashboard(request):
    today = timezone.localdate()
    todays = _orders().filter(date__date=today)
    orders = list(_orders())
    return render(request, 'lab/dashboard.html', {
        'patients': Patient.objects.count(),
        'today_orders': len(todays),
        'today_income': sum((o.paid for o in todays), Decimal('0')),
        'pending': sum(1 for o in orders if not o.completed),
        'due': sum((o.due for o in orders), Decimal('0')),
        'recent': orders[:8],
    })


@login_required
def patient_list(request):
    q = request.GET.get('q', '').strip()
    patients = Patient.objects.all()
    if q:
        patients = patients.filter(Q(name__icontains=q) | Q(phone__icontains=q))
    return render(request, 'lab/patients.html', {'patients': patients[:100], 'q': q})


def _save_form(request, form_class, title, back, instance=None):
    form = form_class(request.POST or None, instance=instance)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Saved.')
        return redirect(back)
    return render(request, 'lab/form.html', {'form': form, 'title': title})


@login_required
def patient_edit(request, pk=None):
    obj = get_object_or_404(Patient, pk=pk) if pk else None
    return _save_form(request, forms.PatientForm, 'Edit patient' if obj else 'New patient', 'patients', obj)


@admin_only
def test_list(request):
    return render(request, 'lab/tests.html', {'tests': LabTest.objects.all()})


@admin_only
def test_edit(request, pk=None):
    obj = get_object_or_404(LabTest, pk=pk) if pk else None
    return _save_form(request, forms.LabTestForm, 'Edit test' if obj else 'New test', 'tests', obj)


@admin_only
def doctor_list(request):
    return render(request, 'lab/doctors.html', {'doctors': Doctor.objects.all()})


@admin_only
def doctor_edit(request, pk=None):
    obj = get_object_or_404(Doctor, pk=pk) if pk else None
    return _save_form(request, forms.DoctorForm, 'Edit doctor' if obj else 'New doctor', 'doctors', obj)


@login_required
def order_list(request):
    return render(request, 'lab/orders.html', {'orders': _orders()[:100]})


@login_required
def order_new(request):
    form = forms.OrderForm(request.POST or None, initial={'patient': request.GET.get('patient'), 'discount': 0, 'paid': 0})
    if request.method == 'POST' and form.is_valid():
        tests = form.cleaned_data['tests']
        with transaction.atomic():
            order = form.save(commit=False)
            if order.doctor:
                net = sum(t.price for t in tests) - order.discount
                order.commission = (net * order.doctor.commission_percent / 100).quantize(Decimal('0.01'))
            order.save()
            OrderItem.objects.bulk_create(OrderItem(order=order, test=t, price=t.price) for t in tests)
        return redirect('bill', order.pk)
    return render(request, 'lab/order_form.html', {'form': form})


@login_required
def bill(request, pk):
    return render(request, 'lab/bill.html', {'order': get_object_or_404(_orders(), pk=pk)})


@login_required
def results(request, pk):
    order = get_object_or_404(_orders(), pk=pk)
    if request.method == 'POST':
        for item in order.items.all():
            item.result = request.POST.get(f'result_{item.pk}', '').strip()[:100]
            item.save(update_fields=['result'])
        messages.success(request, 'Results saved.')
        return redirect('report', order.pk)
    return render(request, 'lab/results.html', {'order': order})


@login_required
def report(request, pk):
    return render(request, 'lab/report.html', {'order': get_object_or_404(_orders(), pk=pk)})


@login_required
@require_POST
def receive_due(request, pk):
    order = get_object_or_404(_orders(), pk=pk)
    order.paid = order.total
    order.save(update_fields=['paid'])
    messages.success(request, 'Full payment received.')
    return redirect('bill', order.pk)


@admin_only
def expenses(request):
    form = forms.ExpenseForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Expense added.')
        return redirect('expenses')
    return render(request, 'lab/expenses.html', {'form': form, 'expenses': Expense.objects.all()[:100]})


@admin_only
def accounts(request):
    today = timezone.localdate()
    form = forms.ResultRangeForm(request.GET or {'start': today.replace(day=1), 'end': today})
    ctx = {'form': form}
    if form.is_valid():
        span = (form.cleaned_data['start'], form.cleaned_data['end'])
        orders = list(_orders().filter(date__date__range=span))
        spent = Expense.objects.filter(date__range=span).aggregate(s=Sum('amount'))['s'] or Decimal('0')
        doctors = {}
        for o in orders:
            if o.doctor:
                row = doctors.setdefault(o.doctor.name, {'orders': 0, 'commission': Decimal('0')})
                row['orders'] += 1
                row['commission'] += o.commission
        collected = sum((o.paid for o in orders), Decimal('0'))
        commission = sum((o.commission for o in orders), Decimal('0'))
        ctx.update(billed=sum((o.total for o in orders), Decimal('0')), collected=collected,
                   due=sum((o.due for o in orders), Decimal('0')), spent=spent, commission=commission,
                   net=collected - spent - commission, doctors=sorted(doctors.items()))
    return render(request, 'lab/accounts.html', ctx)
