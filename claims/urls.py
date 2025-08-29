from django.urls import path
from . import views
from .views import ClaimListView
from django.conf.urls.static import static
from django.conf import settings
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('login/', auth_views.LoginView.as_view(template_name="accounts/login.html"), name="login"),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('signup/', views.signup_view, name='signup'),

    path('', ClaimListView.as_view(), name='claim-list'),
    path('claim/<int:claim_id>/details/', views.claim_detail, name='claim_detail'),
    path('claims/<int:claim_id>/flag/', views.flag_claim, name='flag_claim'),
    path('claims/<int:claim_id>/unflag/', views.unflag_claim, name='unflag_claim'),
    path('claims/<int:claim_id>/add-note/', views.add_note, name='add_note'),
    path('close-modal/', views.close_modal, name='close_modal'),

    path('dashboard/', views.dashboard_view, name="dashboard"),
    path('trigger-500/', views.trigger_500_error, name='trigger_500'),
    path('error/', views.error, name='error'),

]
