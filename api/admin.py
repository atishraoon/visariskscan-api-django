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


@admin.register(CompanyApplication)
class CompanyApplicationAdmin(admin.ModelAdmin):
    list_display = ['email', 'company_name', 'phone', 'country_applying_for', 'submitted_at']
    list_filter = ['country_applying_for', 'submitted_at']
    search_fields = ['email', 'company_name', 'company_gstin', 'phone']
    readonly_fields = ['submitted_at']


@admin.register(DocumentSubmission)
class DocumentSubmissionAdmin(admin.ModelAdmin):
    list_display = ['email', 'phone', 'pdf_file', 'submitted_at']
    list_filter = ['submitted_at']
    search_fields = ['email', 'phone']
    readonly_fields = ['pdf_file', 'submitted_at']