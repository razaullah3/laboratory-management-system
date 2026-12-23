from django import forms

from .models import Doctor, Expense, LabTest, Order, Patient


class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ['name', 'age', 'gender', 'phone', 'address']


class DoctorForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ['name', 'phone', 'commission_percent']


class LabTestForm(forms.ModelForm):
    class Meta:
        model = LabTest
        fields = ['name', 'price', 'unit', 'normal_range']


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['title', 'amount', 'date']
        widgets = {'date': forms.DateInput(attrs={'type': 'date'})}


class OrderForm(forms.ModelForm):
    tests = forms.ModelMultipleChoiceField(LabTest.objects.all(), widget=forms.CheckboxSelectMultiple)

    class Meta:
        model = Order
        fields = ['patient', 'doctor', 'discount', 'paid']

    def clean(self):
        data = super().clean()
        tests, discount, paid = data.get('tests'), data.get('discount'), data.get('paid')
        if tests and discount is not None and paid is not None:
            total = sum(t.price for t in tests) - discount
            if total < 0:
                self.add_error('discount', 'Discount cannot be more than the test charges.')
            elif paid > total:
                self.add_error('paid', f'Paid amount cannot be more than the bill (Rs {total:.0f}).')
        return data


class ResultRangeForm(forms.Form):
    start = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    end = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
