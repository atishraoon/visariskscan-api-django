from django.db import models
from django.core.validators import RegexValidator
from django.db.models.signals import post_delete
from django.dispatch import receiver
import os

class Subscriber(models.Model):
    email = models.EmailField(unique=True)
    phone_no = models.CharField(
        max_length=20,
        blank=False,
        null=True,
        validators=[
            RegexValidator(
                regex=r'^\+?1?\d{9,15}$',
                message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
            )
        ],
        verbose_name="Phone Number",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Subscriber from {self.email} / {self.phone_no} "

    class Meta:
        ordering = ['-created_at']



class PaymentOrder(models.Model):
    STATUS_CHOICES = [
        ('created', 'Created'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
    ]

    razorpay_order_id = models.CharField(max_length=100, unique=True)
    razorpay_payment_id = models.CharField(max_length=100, blank=True, null=True)
    razorpay_signature = models.CharField(max_length=255, blank=True, null=True)

    email = models.EmailField()
    mobile = models.CharField(max_length=15)
    amount = models.IntegerField()
    plan_name = models.CharField(max_length=50)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='created')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.email} - ₹{self.amount // 100} - {self.status}"


class CompanyApplication(models.Model):
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    company_name = models.CharField(max_length=255)
    company_phone = models.CharField(max_length=20, null=True, blank=True)
    company_email = models.EmailField(null=True, blank=True)
    company_address = models.TextField()
    company_gstin = models.CharField(max_length=15,null=True, blank=True)
    country_applying_for = models.CharField(max_length=100)
    company_website = models.URLField()
    description = models.TextField(null=True, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.company_name} - {self.email}"


class DocumentSubmission(models.Model):
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    description = models.TextField()
    pdf_file = models.FileField(upload_to='submissions/pdfs/')
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Doc Submission - {self.email}"


@receiver(post_delete, sender=DocumentSubmission)
def delete_pdf_on_record_delete(sender, instance, **kwargs):
    if instance.pdf_file:
        if os.path.isfile(instance.pdf_file.path):
            os.remove(instance.pdf_file.path)
