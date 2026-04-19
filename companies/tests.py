from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from .models import Company, Executive, Shareholder

from django.contrib.auth.models import User

class EnterpriseManagementTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='testuser', password='testpassword')
        self.client.force_authenticate(user=self.user)
        self.company = Company.objects.create(
            name="Test Company",
            registration_number="1234567890",
            legal_representative="Test Admin",
            capital="1000000.00"
        )
        self.executive = Executive.objects.create(
            company=self.company,
            name="John Doe",
            position="CEO"
        )
        self.shareholder = Shareholder.objects.create(
            company=self.company,
            name="Alice Smith",
            share_ratio="50.00"
        )

    def test_company_crud(self):
        # Create
        data = {
            "name": "New Subsidiary",
            "registration_number": "0987654321",
            "parent_company": self.company.id,
            "is_subsidiary": True
        }
        response = self.client.post(reverse('company-list'), data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Company.objects.count(), 2)

        # Read
        response = self.client.get(reverse('company-detail', args=[self.company.id]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], "Test Company")

        # Update
        response = self.client.patch(reverse('company-detail', args=[self.company.id]), {"name": "Updated Company"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.company.refresh_from_db()
        self.assertEqual(self.company.name, "Updated Company")

        # Delete
        response = self.client.delete(reverse('company-detail', args=[self.company.id]))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Company.objects.count(), 1) # The subsidiary remains, but company is deleted

    def test_company_history(self):
        self.company.name = "First Change"
        self.company.save()
        self.company.name = "Second Change"
        self.company.save()

        response = self.client.get(reverse('company-history', args=[self.company.id]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 3) # Initial + 2 changes

    def test_sync_merge_endpoint(self):
        payload = [
            {
                "registration_number": "1234567890", # Existing, should update
                "name": "Merged Test Company",
                "executives": [
                    {"name": "John Doe", "position": "President"}, # Update existing
                    {"name": "Jane Roe", "position": "CFO"} # Create new
                ],
                "shareholders": [
                    {"name": "Bob Brown", "share_ratio": "100.00"} # Create new
                ]
            },
            {
                "registration_number": "111222333", # New, should create
                "name": "Acme Corp",
                "executives": [],
                "shareholders": []
            }
        ]

        response = self.client.post(reverse('sync-merge'), payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

        # Verify first company updated
        self.company.refresh_from_db()
        self.assertEqual(self.company.name, "Merged Test Company")

        # Verify executives updated/created
        execs = Executive.objects.filter(company=self.company)
        self.assertEqual(execs.count(), 2)
        self.assertTrue(execs.filter(name="John Doe", position="President").exists())
        self.assertTrue(execs.filter(name="Jane Roe", position="CFO").exists())

        # Verify shareholders created
        shares = Shareholder.objects.filter(company=self.company)
        self.assertEqual(shares.count(), 2) # Original + New
        self.assertTrue(shares.filter(name="Bob Brown").exists())

        # Verify second company created
        acme = Company.objects.get(registration_number="111222333")
        self.assertEqual(acme.name, "Acme Corp")
