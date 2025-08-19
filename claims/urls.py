from django.urls import path
from . import views
from .views import ClaimListView

urlpatterns = [
    path('', ClaimListView.as_view(), name='claim-list'),
    path('claim/<int:claim_id>/details/', views.claim_detail, name='claim_detail'),
    path('claims/<int:claim_id>/flag/', views.flag_claim, name='flag_claim'),
    path('claims/<int:claim_id>/unflag/', views.unflag_claim, name='unflag_claim'),
    path('claims/<int:claim_id>/add-note/', views.add_note, name='add_note'),
]