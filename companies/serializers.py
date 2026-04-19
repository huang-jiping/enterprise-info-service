from rest_framework import serializers
from .models import Company, Executive, Shareholder

class ExecutiveSerializer(serializers.ModelSerializer):
    class Meta:
        model = Executive
        fields = '__all__'

class ShareholderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shareholder
        fields = '__all__'

class CompanyBasicSerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = ['id', 'name', 'registration_number', 'is_branch', 'is_subsidiary']

class CompanySerializer(serializers.ModelSerializer):
    executives = ExecutiveSerializer(many=True, read_only=True)
    shareholders = ShareholderSerializer(many=True, read_only=True)
    subsidiaries_or_branches = serializers.SerializerMethodField()

    class Meta:
        model = Company
        fields = '__all__'

    def get_subsidiaries_or_branches(self, obj):
        # Use a basic serializer to prevent infinite recursion
        return CompanyBasicSerializer(obj.subsidiaries_or_branches.all(), many=True, read_only=True).data

# Add history serializers
class CompanyHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company.history.model
        fields = '__all__'

class ExecutiveHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Executive.history.model
        fields = '__all__'

class ShareholderHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Shareholder.history.model
        fields = '__all__'
