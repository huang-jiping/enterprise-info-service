from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CompanyViewSet, ExecutiveViewSet, ShareholderViewSet, SyncMergeView

router = DefaultRouter()
router.register(r'companies', CompanyViewSet)
router.register(r'executives', ExecutiveViewSet)
router.register(r'shareholders', ShareholderViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('sync-merge/', SyncMergeView.as_view(), name='sync-merge'),
]
