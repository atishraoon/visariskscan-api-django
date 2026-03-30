from django.contrib import admin
from .models import *
# Register your models here.

admin.site.register(Subscriber)


@admin.register(PaymentOrder)
class PaymentOrderAdmin(admin.ModelAdmin):
    list_display = ['email', 'plan_name', 'amount', 'status', 'created_at']
    list_filter = ['status', 'plan_name']
    search_fields = ['email', 'razorpay_order_id', 'razorpay_payment_id']
    readonly_fields = ['razorpay_order_id', 'razorpay_payment_id', 'razorpay_signature']
