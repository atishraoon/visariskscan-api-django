from rest_framework import serializers
from .models import Subscriber, CompanyApplication, DocumentSubmission

class SubscriberSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subscriber
        fields = ['email', 'phone_no','created_at']
        read_only_fields = ['created_at']


class CompanyApplicationSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanyApplication
        fields = [
            'email', 'phone', 'company_name', 'company_phone',
            'company_email', 'company_address', 'company_gstin',
            'country_applying_for', 'company_website', 'description'
        ]
        extra_kwargs = {
            'company_phone': {'required': False, 'allow_null': True, 'allow_blank': True},
            'company_email': {'required': False, 'allow_null': True, 'allow_blank': True},
            'description':   {'required': False, 'allow_null': True, 'allow_blank': True},
        }


class DocumentSubmissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentSubmission
        fields = ['email', 'phone', 'description', 'pdf_file']
        extra_kwargs = {
            'pdf_file': {'required': True},
        }

    def validate_pdf_file(self, value):
        if not value.name.endswith('.pdf'):
            raise serializers.ValidationError("Only PDF files are allowed.")
        if value.size > 10 * 1024 * 1024:  # 10 MB limit
            raise serializers.ValidationError("File size must be under 10MB.")
        return value
