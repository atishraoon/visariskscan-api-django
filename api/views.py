from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.core.mail import send_mail
from django.conf import settings
from rest_framework.views import APIView
from .models import *
from .serializers import *
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.http import JsonResponse

import razorpay
import hmac
import hashlib
import json

from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from .models import PaymentOrder
from .utils import send_confirmation_email , send_subscription_confirmation_email

from rest_framework.parsers import MultiPartParser, FormParser, JSONParser


class CompanyApplicationView(APIView):
    parser_classes = [JSONParser, FormParser]

    def post(self, request):
        serializer = CompanyApplicationSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                {'success': False, 'errors': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer.save()

        return Response(
            {'success': True, 'message': 'Application submitted successfully.'},
            status=status.HTTP_201_CREATED
        )


class DocumentSubmissionView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        serializer = DocumentSubmissionSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                {'success': False, 'errors': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )

        instance = serializer.save()

        return Response(
            {
                'success': True,
                'message': 'Document submitted successfully.',
                'file_url': instance.pdf_file.url
            },
            status=status.HTTP_201_CREATED
        )





# Initialize Razorpay client
client = razorpay.Client(
    auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
)

# Plan names mapped to prices
PLAN_MAP = {
    49900: "Basic",   
    99900: "Standerd",        
    999900: "Full",
    89900: "Document checker",
}


class CreateOrderView(APIView):
    """
    POST /api/payments/create-order/
    Body: { "amount": 199, "email": "user@example.com", "mobile": "9876543210" }
    """
    def post(self, request):
        amount = request.data.get('amount')
        email = request.data.get('email')
        mobile = request.data.get('mobile')

        # Validate inputs
        if not all([amount, email, mobile]):
            return Response(
                {"error": "amount, email, and mobile are required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        amount_paise = int(amount) * 100  # Convert ₹ to paise

        if amount_paise not in PLAN_MAP:
            return Response(
                {"error": "Invalid plan amount. Choose 199, 999, or 9999."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Create order in Razorpay
        razorpay_order = client.order.create({
            "amount": amount_paise,
            "currency": "INR",
            "payment_capture": 1,  # Auto-capture payment
            "notes": {
                "email": email,
                "mobile": mobile,
                "plan": PLAN_MAP[amount_paise],
            }
        })

        # Save to database
        PaymentOrder.objects.create(
            razorpay_order_id=razorpay_order['id'],
            email=email,
            mobile=mobile,
            amount=amount_paise,
            plan_name=PLAN_MAP[amount_paise],
            status='created',
        )

        return Response({
            "order_id": razorpay_order['id'],
            "amount": amount_paise,
            "currency": "INR",
            "key": settings.RAZORPAY_KEY_ID,
            "plan_name": PLAN_MAP[amount_paise],
        }, status=status.HTTP_201_CREATED)


class VerifyPaymentView(APIView):
    """
    POST /api/payments/verify/
    Body: { razorpay_order_id, razorpay_payment_id, razorpay_signature }
    """
    def post(self, request):
        order_id = request.data.get('razorpay_order_id')
        payment_id = request.data.get('razorpay_payment_id')
        signature = request.data.get('razorpay_signature')

        if not all([order_id, payment_id, signature]):
            return Response(
                {"error": "Missing payment verification fields."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Verify signature (HMAC-SHA256)
        body = f"{order_id}|{payment_id}"
        expected_signature = hmac.new(
            settings.RAZORPAY_KEY_SECRET.encode(),
            body.encode(),
            hashlib.sha256
        ).hexdigest()

        if expected_signature != signature:
            # Signature mismatch — possible tampered request
            try:
                order = PaymentOrder.objects.get(razorpay_order_id=order_id)
                order.status = 'failed'
                order.save()
            except PaymentOrder.DoesNotExist:
                pass
            return Response(
                {"error": "Payment verification failed. Invalid signature."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Signature valid — update DB and send email
        try:
            order = PaymentOrder.objects.get(razorpay_order_id=order_id)
            order.razorpay_payment_id = payment_id
            order.razorpay_signature = signature
            order.status = 'paid'
            order.save()

            # Send confirmation email
            send_confirmation_email(
                email=order.email,
                plan_name=order.plan_name,
                amount=order.amount // 100,
                payment_id=payment_id,
            )

            return Response({
                "message": "Payment verified successfully!",
                "plan": order.plan_name,
                "email": order.email,
            }, status=status.HTTP_200_OK)

        except PaymentOrder.DoesNotExist:
            return Response(
                {"error": "Order not found."},
                status=status.HTTP_404_NOT_FOUND
            )


@method_decorator(csrf_exempt, name='dispatch')
class RazorpayWebhookView(APIView):
    """
    POST /api/payments/webhook/
    Razorpay calls this automatically after payment events.
    Set this URL in your Razorpay Dashboard → Webhooks.
    """
    def post(self, request):
        webhook_secret = settings.RAZORPAY_KEY_SECRET  # Use a dedicated webhook secret ideally
        
        payload = request.body
        received_sig = request.headers.get('X-Razorpay-Signature', '')

        # Verify webhook signature
        expected_sig = hmac.new(
            webhook_secret.encode(),
            payload,
            hashlib.sha256
        ).hexdigest()

        if not hmac.compare_digest(expected_sig, received_sig):
            return Response({"error": "Invalid webhook signature"}, status=400)

        data = json.loads(payload)
        event = data.get('event')

        if event == 'payment.captured':
            payment = data['payload']['payment']['entity']
            order_id = payment.get('order_id')
            payment_id = payment.get('id')

            try:
                order = PaymentOrder.objects.get(razorpay_order_id=order_id)
                if order.status != 'paid':
                    order.razorpay_payment_id = payment_id
                    order.status = 'paid'
                    order.save()
                    send_confirmation_email(
                        email=order.email,
                        plan_name=order.plan_name,
                        amount=order.amount // 100,
                        payment_id=payment_id,
                    )
            except PaymentOrder.DoesNotExist:
                pass

        return Response({"status": "ok"})



# send email form site
@api_view(['POST'])
def send_contact_email(request):
    data = request.data
    
    try:
       # Transform all field names at once
        transformed_data = {
            'name': data.get('name', ''),
            'email': data['email'],           
            'subject': data.get('subject', ''),
            'message': data['message']
        }
        send_mail(
            subject=f"New Contact Form Submission: {transformed_data['subject']}",
            message=f"""
                    Name: {transformed_data['name']} 
                    Email: {transformed_data['email']}
                    Subject: {transformed_data['subject']}
                    
                    Message:
                    {transformed_data['message']}
                    """,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=['visariskscan@gmail.com'],
            fail_silently=False,
        )
        return JsonResponse({'success': True}, status=status.HTTP_200_OK)
    except KeyError as e:
        return JsonResponse({'error': f'Missing required field: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        
# subscribe user and send confirmation mail
class Subscribe(APIView):
    def post(self, request, *args, **kwargs):
        email = request.data.get('email', '').strip()
        phone_no = request.data.get('phone_no', '').strip()
        
        if not email:
            return Response(
                {'error': 'Email is required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            validate_email(email)
        except ValidationError:
            return Response(
                {'error': 'Enter a valid email address'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if email already exists
        if Subscriber.objects.filter(email=email).exists():
            return Response(
                {'error': 'This email is already subscribed'},
                status=status.HTTP_409_CONFLICT
            )
        
        subscriber = Subscriber.objects.create(email=email, phone_no=phone_no)
        serializer = SubscriberSerializer(subscriber)
 
        send_subscription_confirmation_email(email)
        
        return Response(serializer.data, status=status.HTTP_201_CREATED)


 


