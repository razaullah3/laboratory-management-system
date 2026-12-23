from django.urls import path

from . import views as v

urlpatterns = [
    path('', v.dashboard, name='dashboard'),
    path('patients/', v.patient_list, name='patients'),
    path('patients/new/', v.patient_edit, name='patient_new'),
    path('patients/<int:pk>/', v.patient_edit, name='patient_edit'),
    path('orders/', v.order_list, name='orders'),
    path('orders/new/', v.order_new, name='order_new'),
    path('orders/<int:pk>/bill/', v.bill, name='bill'),
    path('orders/<int:pk>/results/', v.results, name='results'),
    path('orders/<int:pk>/report/', v.report, name='report'),
    path('orders/<int:pk>/receive/', v.receive_due, name='receive_due'),
    path('tests/', v.test_list, name='tests'),
    path('tests/new/', v.test_edit, name='test_new'),
    path('tests/<int:pk>/', v.test_edit, name='test_edit'),
    path('doctors/', v.doctor_list, name='doctors'),
    path('doctors/new/', v.doctor_edit, name='doctor_new'),
    path('doctors/<int:pk>/', v.doctor_edit, name='doctor_edit'),
    path('expenses/', v.expenses, name='expenses'),
    path('accounts/', v.accounts, name='accounts'),
]
