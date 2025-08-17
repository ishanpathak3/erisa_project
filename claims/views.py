# from django.shortcuts import render
# from django.http import HttpResponse

# # Create your views here.
# def dashboard(request):
#     return HttpResponse("Claims Dashboard - Total Claims: 42")
from django.views.generic import ListView
from .models import Claim

class ClaimListView(ListView):
    model = Claim
    template_name = "claims/claim_list.html"
    context_object_name = "claims"
    # paginate_by = 10

