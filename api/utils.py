from django.core.mail import send_mail
from django.conf import settings

def send_confirmation_email(email, plan_name, amount, payment_id):
    subject = f"Payment Confirmed — {plan_name} Plan"

    message = f"""
Hi there!

Your payment was successful. Here are your details:

  Plan:        {plan_name}
  Amount Paid: ₹{amount}
  Payment ID:  {payment_id}

You now have full access to the {plan_name} plan.
If you have any questions, reply to this email.

Thank you for your purchase!
    """

    html_message = f"""
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: auto; padding: 30px; border: 1px solid #eee; border-radius: 10px;">
        <h2 style="color: #4f46e5;">✅ Payment Successful!</h2>
        <p>Hi there! Thank you for your purchase.</p>
        <table style="width: 100%; border-collapse: collapse; margin: 20px 0;">
            <tr><td style="padding: 8px; color: #666;">Plan</td><td style="padding: 8px; font-weight: bold;">{plan_name}</td></tr>
            <tr style="background:#f9f9f9"><td style="padding: 8px; color: #666;">Amount Paid</td><td style="padding: 8px; font-weight: bold;">₹{amount}</td></tr>
            <tr><td style="padding: 8px; color: #666;">Payment ID</td><td style="padding: 8px; font-family: monospace;">{payment_id}</td></tr>
        </table>
        <p>You now have full access to the <strong>{plan_name}</strong> plan.</p>
        <p style="color: #999; font-size: 12px;">If you have questions, reply to this email.</p>
    </div>
    """

    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
        html_message=html_message,
        fail_silently=False,
    )



def send_subscription_confirmation_email(email):
    subject = "Welcome! You're Now Subscribed 🎉"

    message = """
Hi there!

You've successfully subscribed to our service.

You'll now receive the latest updates, insights, and alerts directly to your inbox.

If you ever wish to unsubscribe, you can do so at any time from your account settings.

Thank you for being with us!

— The VisaRiskScan Team
    """

    html_message = """
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: auto; padding: 30px; border: 1px solid #eee; border-radius: 10px;">
    <h2 style="color: #4f46e5;">🎉 You're Subscribed!</h2>
    <p>Hi there! Welcome aboard.</p>
    <p style="color: #444; line-height: 1.6;">
        You've successfully subscribed to <strong>VisaRiskScan</strong>.
        You'll now receive the latest updates, insights, and alerts directly to your inbox.
    </p>
    <div style="background: #f0f4ff; border-left: 4px solid #4f46e5; padding: 15px 20px; border-radius: 6px; margin: 20px 0;">
        <p style="margin: 0; color: #4f46e5; font-weight: bold;">What's Next?</p>
        <ul style="margin: 10px 0 0; padding-left: 18px; color: #555; font-size: 14px; line-height: 1.8;">
            <li>
                <strong>Complete your payment</strong> — Once your payment is confirmed, your requested
                report will be delivered to this inbox within <strong>30–40 minutes</strong>.
            </li>
            <li style="margin-top: 8px;">
                <strong>Need assistance?</strong> — Feel free to reply to this email or reach out to us directly at
                <a href="mailto:Support.visariskscan@gmail.com" style="color: #4f46e5; text-decoration: none;">
                    Support.visariskscan@gmail.com
                </a>. We're here to help.
            </li>
        </ul>
    </div>
    <p style="color: #999; font-size: 12px; margin-top: 30px;">
        If you wish to unsubscribe, you can do so anytime from your account settings.<br/>
        Questions? Just reply to this email — we're happy to help.
    </p>
    <p style="color: #4f46e5; font-weight: bold; margin-top: 10px;">— The VisaRiskScan Team</p>
</div>
    """

    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
        html_message=html_message,
        fail_silently=False,
    )
