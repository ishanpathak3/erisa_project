from django.urls import path
from .views import ClaimListView

urlpatterns = [
    path('', ClaimListView.as_view(), name='claim-list'),
]