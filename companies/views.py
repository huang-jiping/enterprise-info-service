from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db import transaction
from .models import Company, Executive, Shareholder
from .serializers import (
    CompanySerializer, CompanyHistorySerializer,
    ExecutiveSerializer, ExecutiveHistorySerializer,
    ShareholderSerializer, ShareholderHistorySerializer
)

class SyncMergeView(APIView):
    """
    Endpoint for synchronizing and merging company data from multiple sources.
    Expects a payload like:
    {
        "registration_number": "123456789",
        "name": "Updated Company Name",
        "legal_representative": "John Doe",
        ...
        "executives": [{"name": "Jane Doe", "position": "CEO"}],
        "shareholders": [{"name": "Acme Corp", "share_ratio": "100.0"}]
    }
    """
    @transaction.atomic
    def post(self, request, *args, **kwargs):
        data = request.data
        if not data:
            return Response({"error": "No data provided"}, status=status.HTTP_400_BAD_REQUEST)

        # We assume data could be a list of companies or a single company
        if isinstance(data, dict):
            data = [data]

        results = []
        for company_data in data:
            registration_number = company_data.get('registration_number')
            if not registration_number:
                results.append({"error": "Missing registration_number", "data": company_data})
                continue

            executives_data = company_data.pop('executives', [])
            shareholders_data = company_data.pop('shareholders', [])

            # Upsert Company
            company, created = Company.objects.update_or_create(
                registration_number=registration_number,
                defaults=company_data
            )

            # Upsert Executives
            for exec_data in executives_data:
                Executive.objects.update_or_create(
                    company=company,
                    name=exec_data.get('name'),
                    defaults=exec_data
                )

            # Upsert Shareholders
            for share_data in shareholders_data:
                Shareholder.objects.update_or_create(
                    company=company,
                    name=share_data.get('name'),
                    defaults=share_data
                )

            results.append({
                "registration_number": registration_number,
                "status": "created" if created else "updated"
            })

        return Response(results, status=status.HTTP_200_OK)

class CompanyViewSet(viewsets.ModelViewSet):
    queryset = Company.objects.all()
    serializer_class = CompanySerializer

    @action(detail=True, methods=['get'])
    def history(self, request, pk=None):
        company = self.get_object()
        history = company.history.all()
        serializer = CompanyHistorySerializer(history, many=True)
        return Response(serializer.data)


class ExecutiveViewSet(viewsets.ModelViewSet):
    queryset = Executive.objects.all()
    serializer_class = ExecutiveSerializer

    @action(detail=True, methods=['get'])
    def history(self, request, pk=None):
        executive = self.get_object()
        history = executive.history.all()
        serializer = ExecutiveHistorySerializer(history, many=True)
        return Response(serializer.data)


class ShareholderViewSet(viewsets.ModelViewSet):
    queryset = Shareholder.objects.all()
    serializer_class = ShareholderSerializer

    @action(detail=True, methods=['get'])
    def history(self, request, pk=None):
        shareholder = self.get_object()
        history = shareholder.history.all()
        serializer = ShareholderHistorySerializer(history, many=True)
        return Response(serializer.data)
