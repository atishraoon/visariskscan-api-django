from django.db import models
from django.core.validators import RegexValidator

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