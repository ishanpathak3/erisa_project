from django.views.generic import ListView
from .models import Claim, ClaimDetail, Flag
from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404

class ClaimListView(ListView):
    model = Claim
    template_name = "claims/claim_list.html"
    context_object_name = "claims"
    paginate_by = 10

    def get_queryset(self):
        # Get all claims
        queryset = Claim.objects.all()
        
    
        for claim in queryset:
            # Attach active flags directly to the claim object
            claim.active_flags = claim.flags.filter(is_active=True)

        return queryset

def claim_detail(request, claim_id):
    claim = get_object_or_404(Claim, id=claim_id)
    claim_detail = get_object_or_404(ClaimDetail, claim = claim)

    claim.active_flags = claim.flags.filter(is_active=True)
    
    return render(request, 'claims/claim_detail.html', {'claim': claim, 'claim_detail': claim_detail})



def flag_claim(request, claim_id):
    claim = get_object_or_404(Claim, id=claim_id)
    reason = request.POST.get('reason', '').strip()
    
    if not reason:
        return HttpResponse("Reason is required", status=400)
    
    # Create new flag
    Flag.objects.create(
        claim=claim,
        user=request.user if request.user.is_authenticated else None,
        reason=reason,
        is_active=True
    )
    
    # ADD THIS LINE - Attach active flags like in your ListView
    claim.active_flags = claim.flags.filter(is_active=True)
    
    # Get updated data for context
    claim_detail = get_object_or_404(ClaimDetail, claim=claim)
    
    # Return the multi-target response
    return render(request, 'claims/flag_response.html', {
        'claim': claim, 
        'claim_detail': claim_detail
    })

def unflag_claim(request, claim_id):
    claim = get_object_or_404(Claim, id=claim_id)
    
    # Deactivate all flags for this claim
    claim.flags.filter(is_active=True).update(is_active=False)
    
    # ADD THIS LINE - Attach active flags like in your ListView
    claim.active_flags = claim.flags.filter(is_active=True)
    
    # Get updated data for context
    claim_detail = get_object_or_404(ClaimDetail, claim=claim)
    
    # Return the multi-target response
    return render(request, 'claims/flag_response.html', {
        'claim': claim, 
        'claim_detail': claim_detail
    })