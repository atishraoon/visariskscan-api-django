from django.urls import path
from .views import *


urlpatterns = [
    path('contact/', send_contact_email, name='send_contact_email'),
    path('subscribe/', Subscribe.as_view(), name='subscribe'),
    
    path('create-order/', CreateOrderView.as_view(), name='create-order'),
    path('verify/', VerifyPaymentView.as_view(), name='verify-payment'),
    path('webhook/', RazorpayWebhookView.as_view(), name='razorpay-webhook'),
]

 