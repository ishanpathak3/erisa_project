from django.views.generic import ListView
from .models import Claim, ClaimDetail, Flag, Note
from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q, Count, Prefetch, Sum, Count
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from .forms import SignUpForm
from django.contrib.auth import login
import json, re
from django.db.models.functions import TruncMonth
from django.http import Http404


# helper method to chronologically order both notes and flags
def get_combined_activities(claim):
    """Combine notes and flags into a single chronologically ordered list"""
    activities = []

    for note in claim.notes.all():
        activities.append({
            'user': note.user,
            'text': note.text,
            'created_at': note.created_at,
            'is_active': True,
            'is_flag': False,
        })

    for flag in claim.flags.all():
        activities.append({
            'user': flag.user,
            'text': flag.reason,
            'created_at': flag.created_at,
            'is_active': flag.is_active,
            'is_flag': True,
        })

    # Sort by newest first
    activities.sort(key=lambda x: x['created_at'], reverse=True)
    return activities



class ClaimListView(LoginRequiredMixin, ListView):
    login_url = 'login'
    model = Claim
    template_name = "claims/claim_list.html"
    context_object_name = "claims"
    paginate_by = 10

    def get_queryset(self):

        queryset = Claim.objects.prefetch_related(
            Prefetch(
                'flags',
                queryset=Flag.objects.filter(is_active=True),
                to_attr='active_flags'
            )
        ).annotate(
            active_flag_count=Count('flags', filter=Q(flags__is_active=True))
        )

        search_query = self.request.GET.get('search')
        status_filter = self.request.GET.get('status')
        flag_status = self.request.GET.get('flag_status')
        insurer_name = self.request.GET.get('insurer_name')
        discharge_date = self.request.GET.get('discharge_date')
        min_billed_amount = self.request.GET.get('min_billed_amount')
        max_billed_amount = self.request.GET.get('max_billed_amount')
        min_paid_amount = self.request.GET.get('min_paid_amount')
        max_paid_amount = self.request.GET.get('max_paid_amount')

        if search_query:
            queryset = queryset.filter(
                Q(patient_name__icontains=search_query) |
                Q(id__icontains=search_query)
            )

        if status_filter:
            queryset = queryset.filter(status=status_filter)

        if flag_status == 'flagged':
            queryset = queryset.filter(active_flag_count__gt=0)
        elif flag_status == 'unflagged':
            queryset = queryset.filter(active_flag_count=0)

        if insurer_name:
            queryset = queryset.filter(insurer_name=insurer_name)

        if discharge_date:
            queryset = queryset.filter(discharge_date=discharge_date)

        if min_billed_amount:
            queryset = queryset.filter(billed_amount__gte=min_billed_amount)

        if max_billed_amount:
            queryset = queryset.filter(billed_amount__lte=max_billed_amount)

        if min_paid_amount:
            queryset = queryset.filter(paid_amount__gte=min_paid_amount)

        if max_paid_amount:
            queryset = queryset.filter(paid_amount__lte=max_paid_amount)

        return queryset.order_by('-discharge_date')
        # return queryset

    def is_desktop_device(self):
        user_agent = self.request.META.get('HTTP_USER_AGENT', '').lower()
        mobile_regex = r"(iphone|ipod|android|blackberry|windows phone|mobile)"
        return not re.search(mobile_regex, user_agent)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Get distinct insurer names for dropdown
        context['insurer_options'] = Claim.objects.values_list(
            'insurer_name', flat=True).distinct().order_by('insurer_name')
        
        # query string without page parameter for pagination
        get_copy = self.request.GET.copy()
        get_copy.pop('page', None)  # Remove page if it exists
        context['query_string'] = get_copy.urlencode()

        context['is_desktop'] = self.is_desktop_device()

        return context

    def render_to_response(self, context, **response_kwargs):
        # Check if this is an HTMX request
        if self.request.headers.get('HX-Request'):
            # Return just the table template for HTMX requests
            return render(self.request, "claims/claim_table.html", context)

        # Regular request - render full page
        return super().render_to_response(context, **response_kwargs)


@login_required(login_url='login')
def claim_detail(request, claim_id):
    claim = get_object_or_404(Claim, id=claim_id)
    claim_detail = get_object_or_404(ClaimDetail, claim=claim)

    claim.active_flags = claim.flags.filter(is_active=True)

    combined_activities = get_combined_activities(claim)

    cpt_codes_list = []
    if hasattr(claim_detail, 'cpt_codes') and claim_detail.cpt_codes:
        cpt_codes_list = [code.strip() for code in claim_detail.cpt_codes.split(',')]

    can_unflag = request.user.is_staff or claim.flags.filter(user=request.user, is_active=True).exists()

    return render(request, 'claims/claim_detail.html', {
        'claim': claim,
        'claim_detail': claim_detail,
        'combined_activities': combined_activities,
        'cpt_codes_list': cpt_codes_list,
        'can_unflag': can_unflag
    })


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

    claim.active_flags = claim.flags.filter(is_active=True)

    claim_detail = get_object_or_404(ClaimDetail, claim=claim)

    combined_activities = get_combined_activities(claim)

    return render(request, 'claims/flag_response.html', {
        'claim': claim,
        'claim_detail': claim_detail,
        'combined_activities': combined_activities
    })


def unflag_claim(request, claim_id):
    claim = get_object_or_404(Claim, id=claim_id)

    claim.flags.filter(is_active=True).update(is_active=False)

    claim.active_flags = claim.flags.filter(is_active=True)

    claim_detail = get_object_or_404(ClaimDetail, claim=claim)

    combined_activities = get_combined_activities(claim)

    return render(request, 'claims/flag_response.html', {
        'claim': claim,
        'claim_detail': claim_detail,
        'combined_activities': combined_activities
    })


def add_note(request, claim_id):
    claim = get_object_or_404(Claim, id=claim_id)
    note_text = request.POST.get('note_text', '').strip()

    if not note_text:
        return HttpResponse("Note text is required", status=400)

    # Create new note
    Note.objects.create(
        claim=claim,
        user=request.user if request.user.is_authenticated else None,
        text=note_text
    )

    claim_detail = get_object_or_404(ClaimDetail, claim=claim)

    combined_activities = get_combined_activities(claim)

    return render(request, 'claims/note_response.html', {
        'claim': claim,
        'claim_detail': claim_detail,
        'combined_activities': combined_activities
    })


def close_modal(request):
    """Return empty content to close modal"""
    return HttpResponse("")




# Bonus Stuff for the challenge

def signup_view(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # Log in immediately after signup
            return redirect('claim-list')
        
    else:
        form = SignUpForm()
    return render(request, 'accounts/signup.html', {'form': form})



@login_required(login_url='login')
@staff_member_required
def dashboard_view(request):
        total_claims = Claim.objects.count()
        active_flags_count = Flag.objects.filter(is_active=True).count()
        total_billed = Claim.objects.aggregate(Sum("billed_amount"))["billed_amount__sum"] or 0
        total_paid = Claim.objects.aggregate(Sum("paid_amount"))["paid_amount__sum"] or 0
        avg_underpayment = (total_billed - total_paid) / total_claims if total_claims else 0

        active_flags = (
            Flag.objects.filter(is_active=True)
            .select_related('claim')
            .order_by('-created_at')[:5]
        )


        insurer_stats = list(
            Claim.objects.values('insurer_name').annotate(count=Count('id')).order_by('-count')
        )
        
        insurer_labels = json.dumps([i['insurer_name'] for i in insurer_stats])
        insurer_counts = json.dumps([i['count'] for i in insurer_stats])



        timeline_stats = list(
            Claim.objects.annotate(month=TruncMonth('discharge_date'))
            .values('month')
            .annotate(count=Count('id'))
            .order_by('month')
        )
        timeline_labels = json.dumps([i['month'].strftime('%Y-%m') for i in timeline_stats])
        timeline_counts = json.dumps([i['count'] for i in timeline_stats])
        
        return render(request, "accounts/dashboard.html", {
            "total_claims": total_claims,
            "active_flags_count": active_flags_count,
            "total_billed": total_billed,
            "total_paid": total_paid,
            "avg_underpayment": avg_underpayment,
            "active_flags": active_flags,
            "insurer_labels": insurer_labels,
            "insurer_counts": insurer_counts,
            "timeline_labels": timeline_labels,
            "timeline_counts": timeline_counts,
        })


def custom_404(request, exception):
    return render(request, '404.html', status=404)

def custom_500(request):
    return render(request, '500.html', status=500)


def error(request):
    return render(request, '404.html')


def trigger_500_error(request):
    return render(request, '500.html')
    


